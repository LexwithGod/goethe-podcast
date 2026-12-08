#!/usr/bin/env python3
"""
Enriches all episodes in data/ep_*.json with vocabulary pronunciation data:
  1. Official studio German dictionary MP3 + IPA from DWDS (https://www.dwds.de)
  2. Additional IPA phonetic transcriptions from German Wiktionary (de.wiktionary.org)
  3. Local AAC (.m4a) fallback audio (audio/vocab/*.m4a via macOS Anna de_DE) for idioms/compounds not in DWDS
  4. Exact podcast context jump timestamp (context_sec, context_time) interpolated from transcript timestamps

Usage: python3 enrich_pronunciation.py
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.parse
import urllib.request

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
AUDIO_DIR = BASE_DIR / "audio" / "vocab"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "GoethePodcastStudy/1.0 (https://github.com/LexwithGod/goethe-podcast)"}


def parse_hms(ts: str) -> int:
    parts = [int(x) for x in re.findall(r"\d+", str(ts or ""))]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return 0


def fmt_mmss(sec: int) -> str:
    sec = max(0, int(sec))
    return f"{sec // 60:02d}:{sec % 60:02d}"


def clean_lemma(v: dict) -> str:
    """Extract a clean single-word dictionary lookup lemma if possible."""
    w = (v.get("word") or "").strip()
    # Remove trailing article/plural annotations like ", der; -s, -"
    w = re.split(r"[,;(/]", w)[0].strip()
    # Strip leading German articles or reflexive/pronoun markers
    w = re.sub(r"^(?:der|die|das|ein|eine|sich|etw\.|etwas|jdn\.|jdm\.|jemanden|jemandem)\s+", "", w, flags=re.I).strip()
    w = re.sub(r"^(?:sich|etw\.|jdn\.|jdm\.)\s+", "", w, flags=re.I).strip()
    # Strip trailing punctuation
    w = w.strip(" .!?„“\"'–-")
    return w


def clean_speech_text(v: dict) -> str:
    """Build natural German text to pronounce for TTS fallback."""
    w = (v.get("word") or "").strip()
    # Remove editorial annotations like "; -s, -" or "(Pl.)"
    w = re.sub(r";.*$", "", w).strip()
    w = re.sub(r"\([^)]*\)", "", w).strip()
    w = re.sub(r"\betw\.\s*", "etwas ", w)
    w = re.sub(r"\bjdn\.\s*", "jemanden ", w)
    w = re.sub(r"\bjdm\.\s*", "jemandem ", w)
    w = re.sub(r"\bjd\.\s*", "jemand ", w)
    # Remove trailing ", der/die/das"
    m = re.match(r"^(.+?),\s*(der|die|das)$", w, flags=re.I)
    if m:
        w = f"{m.group(2).lower()} {m.group(1).strip()}"
    else:
        art = (v.get("article") or "").strip()
        art_clean = re.sub(r"\s*\([^)]*\)", "", art).strip()
        if art_clean in ("der", "die", "das") and not re.match(r"^(der|die|das)\s+", w, flags=re.I):
            w = f"{art_clean} {w}"
    return re.sub(r"\s+", " ", w).strip()


def slugify(text: str) -> str:
    rep = {"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue"}
    s = "".join(rep.get(c, c) for c in text)
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").lower()
    h = hashlib.md5(text.encode("utf-8")).hexdigest()[:6]
    return f"{s[:36]}_{h}" if s else h


def fetch_dwds(lemma: str) -> dict:
    """Fetch studio MP3 URL and IPA from DWDS for a single German lemma."""
    if not lemma or " " in lemma:
        return {}
    url = f"https://www.dwds.de/wb/{urllib.parse.quote(lemma)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode("utf-8", errors="ignore")
        mp3s = re.findall(r"https?://www\.dwds\.de/audio/[^\"'\s]+\.mp3", html)
        ipas = re.findall(r'dwdswb-ipa[^>]*>([^<]+)<', html)
        out = {}
        if mp3s:
            out["audio_url"] = mp3s[0]
            out["audio_source"] = "dwds"
        if ipas:
            out["ipa"] = ipas[0].strip().strip("[]/")
        return out
    except Exception:
        return {}


def fetch_wiktionary_ipa_batch(lemmas: list) -> dict:
    """Batch-fetch IPA from de.wiktionary.org for single words missing IPA."""
    results = {}
    unique = sorted({l for l in lemmas if l and " " not in l})
    chunk_size = 30
    for i in range(0, len(unique), chunk_size):
        batch = unique[i : i + chunk_size]
        titles = "|".join(batch)
        url = (
            "https://de.wiktionary.org/w/api.php?action=query&prop=revisions"
            "&rvprop=content&rvslots=main&format=json&redirects=1&titles="
            + urllib.parse.quote(titles)
        )
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
            pages = data.get("query", {}).get("pages", {})
            for page in pages.values():
                title = page.get("title", "")
                revs = page.get("revisions") or []
                if not revs:
                    continue
                wt = revs[0].get("slots", {}).get("main", {}).get("*", "")
                m = re.search(r"\{\{Lautschrift\|([^}|]+)", wt)
                if m:
                    ipa = m.group(1).strip().strip("[]/")
                    if ipa and ipa != "…" and ipa != "...":
                        results[title] = ipa
                        results[title.lower()] = ipa
        except Exception as e:
            print("Wiktionary batch err:", e)
    return results


def generate_tts_m4a(speech_text: str) -> str:
    """Generate compact AAC .m4a using macOS Anna (de_DE) + afconvert."""
    slug = slugify(speech_text)
    out_path = AUDIO_DIR / f"{slug}.m4a"
    rel_path = f"audio/vocab/{slug}.m4a"
    if out_path.exists() and out_path.stat().st_size > 1000:
        return rel_path
    with tempfile.NamedTemporaryFile(suffix=".aiff", delete=False) as tf:
        aiff_path = Path(tf.name)
    try:
        subprocess.run(
            ["say", "-v", "Anna", "-r", "165", "-o", str(aiff_path), speech_text],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["afconvert", "-f", "m4af", "-d", "aac", "-b", "48000", str(aiff_path), str(out_path)],
            check=True,
            capture_output=True,
        )
        return rel_path
    finally:
        if aiff_path.exists():
            aiff_path.unlink()


def compute_line_anchors(ep: dict) -> list:
    """Build sorted (line_num, seconds) anchors from episode timestamps & duration."""
    anchors = [(0, 0)]
    max_line = 0
    for b in ep.get("blocks", []):
        nums = [int(x) for x in re.findall(r"\d+", str(b.get("lines", "")))]
        if nums:
            max_line = max(max_line, max(nums))
        if b.get("type") == "timestamp":
            t_sec = parse_hms(b.get("time", ""))
            l_num = nums[0] if nums else max_line
            if l_num > 0 and t_sec > 0:
                anchors.append((l_num, t_sec))
    total_sec = parse_hms(ep.get("duration", "")) or (anchors[-1][1] + 90)
    if max_line > anchors[-1][0]:
        anchors.append((max_line + 2, total_sec))
    # Ensure strictly increasing
    anchors.sort(key=lambda x: x[0])
    dedup = []
    for l, s in anchors:
        if not dedup or l > dedup[-1][0]:
            dedup.append((l, max(s, dedup[-1][1] if dedup else 0)))
    return dedup


def interpolate_sec(line_num: int, anchors: list) -> int:
    if line_num <= 0 or not anchors:
        return 0
    for i in range(len(anchors) - 1):
        l1, s1 = anchors[i]
        l2, s2 = anchors[i + 1]
        if l1 <= line_num <= l2:
            if l2 == l1:
                return s1
            ratio = (line_num - l1) / (l2 - l1)
            return max(0, int(round(s1 + ratio * (s2 - s1))) - 2)
    return max(0, anchors[-1][1] - 5)


def find_vocab_context(v: dict, ep: dict, anchors: list):
    """Return (context_sec, context_time) from block.start_sec (ASR) or line-number interpolation."""
    # 0. Explicit [MM:SS] in quote_de (Easy German ASR quotes)
    q = v.get("quote_de") or ""
    mt = re.search(r"\[(\d{1,2}:\d{2})\]", q)
    if mt:
        sec = max(0, parse_hms(mt.group(1)) - 2)
        return sec, fmt_mmss(sec)

    # 1. Explicit [Z. 46] in quote_de (Goethe PDF scripts)
    m = re.search(r"\[Z\.\s*(\d+)", q)
    if m:
        sec = interpolate_sec(int(m.group(1)), anchors)
        return sec, fmt_mmss(sec)

    # 2. Match word stem in transcript blocks
    lemma = clean_lemma(v).lower()
    tokens = [
        t for t in re.findall(r"[a-zäöüß]{4,}", lemma)
        if t not in (
            "eine", "einen", "einem", "einer", "etwas", "sich", "nicht",
            "sein", "haben", "werden", "machen", "gehen", "stellen", "nehmen",
            "kommen", "bringen", "lassen", "geben", "halten", "bleiben",
        )
    ]
    search_key = tokens[0] if tokens else lemma
    if not search_key:
        return None, None
    for b in ep.get("blocks", []):
        if b.get("type") == "timestamp":
            continue
        de = (b.get("de") or "").lower()
        if search_key in de:
            if b.get("start_sec") is not None:
                sec = max(0, int(b["start_sec"]) - 1)
                return sec, fmt_mmss(sec)
            nums = [int(x) for x in re.findall(r"\d+", str(b.get("lines", "")))]
            if nums:
                sec = interpolate_sec(nums[0], anchors)
                return sec, fmt_mmss(sec)
    return None, None


def main():
    ep_files = sorted(DATA_DIR.rglob("ep_*.json"))
    episodes = [(fp, json.loads(fp.read_text(encoding="utf-8"))) for fp in ep_files]

    # Collect unique single-word lemmas that still need DWDS audio or IPA
    all_lemmas = set()
    for _, ep in episodes:
        for v in ep.get("vocabulary", []):
            if v.get("audio_url") and v.get("ipa"):
                continue
            lem = clean_lemma(v)
            if lem and " " not in lem:
                all_lemmas.add(lem)

    dwds_cache = {}
    if all_lemmas:
        print(f"Querying DWDS for {len(all_lemmas)} unique single-word lemmas...")
        with ThreadPoolExecutor(max_workers=12) as ex:
            futs = {ex.submit(fetch_dwds, lem): lem for lem in all_lemmas}
            for fut in as_completed(futs):
                lem = futs[fut]
                dwds_cache[lem] = fut.result()

        dwds_hits = sum(1 for d in dwds_cache.values() if d.get("audio_url"))
        dwds_ipa = sum(1 for d in dwds_cache.values() if d.get("ipa"))
        print(f"DWDS hits -> audio: {dwds_hits}/{len(all_lemmas)}, IPA: {dwds_ipa}/{len(all_lemmas)}")

    # Fetch missing IPA from German Wiktionary in batches
    missing_ipa = [lem for lem in all_lemmas if not dwds_cache.get(lem, {}).get("ipa")]
    wikt_ipa = {}
    if missing_ipa:
        print(f"Querying German Wiktionary for {len(missing_ipa)} missing IPAs...")
        wikt_ipa = fetch_wiktionary_ipa_batch(missing_ipa)
        print(f"Wiktionary IPA hits: {len(wikt_ipa) // 2}")

    # Apply to all episodes and generate TTS fallback .m4a for non-DWDS items
    stats = {"total": 0, "dwds": 0, "tts": 0, "ipa": 0, "ctx": 0}
    for fp, ep in episodes:
        anchors = compute_line_anchors(ep)
        changed = False
        for v in ep.get("vocabulary", []):
            stats["total"] += 1
            lem = clean_lemma(v)
            info = dwds_cache.get(lem, {})

            # IPA
            if not v.get("ipa"):
                ipa = info.get("ipa") or wikt_ipa.get(lem) or wikt_ipa.get(lem.lower()) or ""
                if ipa:
                    v["ipa"] = ipa
                    changed = True
            if v.get("ipa"):
                stats["ipa"] += 1

            # Audio: preserve existing or populate DWDS studio MP3 / local AAC .m4a
            if not v.get("audio_url"):
                if info.get("audio_url"):
                    v["audio_url"] = info["audio_url"]
                    v["audio_source"] = "dwds"
                else:
                    speech = clean_speech_text(v)
                    v["audio_url"] = generate_tts_m4a(speech)
                    v["audio_source"] = "tts"
                changed = True

            if v.get("audio_source") == "dwds":
                stats["dwds"] += 1
            else:
                stats["tts"] += 1

            # Podcast context jump timestamp
            if v.get("context_sec") is None:
                sec, t_str = find_vocab_context(v, ep, anchors)
                if sec is not None:
                    v["context_sec"] = sec
                    v["context_time"] = t_str
                    changed = True
            if v.get("context_sec") is not None:
                stats["ctx"] += 1

        if changed:
            fp.write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"Done! Total vocab: {stats['total']} | DWDS studio MP3: {stats['dwds']} | "
        f"Local de-DE AAC: {stats['tts']} | IPA: {stats['ipa']} | Podcast context jumps: {stats['ctx']}"
    )


if __name__ == "__main__":
    main()
