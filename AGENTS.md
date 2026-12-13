# AGENTS.md — Cross-Device Agent Operating Manual

Any AI coding/assistant agent (Antigravity, Claude Code, Codex, Cursor, etc.) opening this repository on **any device** MUST read this file and `CONTEXT.md` first before making changes.

## 1. Mandatory Git Sync Protocol (Zero-Cost Cross-Device Continuity)

All code, episode data, PDFs, HTML builds, and context changes MUST be tracked and synchronized via Git (`git@github.com:LexwithGod/goethe-podcast.git`, branch `main`):

1. **Before starting any work**:
   ```bash
   git pull --rebase origin main
   ```
2. **After every meaningful change** (new episode, translation fix, UI feature, preference update, or workflow adjustment):
   - Run `python3 build.py` to regenerate `episodes.json` and `index.html`.
   - Update `CONTEXT.md` (and `AGENTS.md` if workflow/preferences changed) so the next session on any machine has 100% up-to-date context without relying on chat history.
   - Verify JSON validity (`python3 -m json.tool`) and audit completeness.
   - Commit and push:
     ```bash
     git add -A
     git commit -m "<type>: <concise summary>"
     git push origin main
     ```
3. Never leave unpushed local-only context or uncommitted generated `index.html` changes at the end of a task.

## 2. User Requirements & Quality Standards

- **Podcast Channels (Multi-Channel Reader)**:
  1. **Goethe-Institut Europanetzwerk Deutsch — *kurz & bündig*** (Season 2: *Sie verändern Deutschland*, `data/ep_*.json`)
  2. **Easy German Podcast** (*Deutsch lernen mit Muttersprachlern*, starting from Nov 2026 episodes `#707+`, `data/easygerman/ep_*.json`)
- **Trilingual Parallel Transcript (`blocks`)**:
  - Preserve **100%** of the German transcript verbatim (never truncate or summarize), including speaker labels, topic/question headings (`type: "question"`), `Worterklärung` boxes, timestamps (`[Zeit: MM:SS]` or per-block `start_sec` + `time` with clickable `▶ MM:SS` audio jump), and footnotes.
  - For Easy German (official transcripts are paywalled), transcribe the free public RSS MP3 locally using `faster-whisper` (`small`, Apple Silicon `device="mps"`, `compute_type="float16"`, `vad_filter=False`) and lightly fix obvious ASR typos while preserving exact spoken German.
  - Provide idiomatic Chinese (`zh`) and natural English (`en`) translations for every block.
- **Top Sticky Audio Player & Persistent Progress**:
  - Every episode must include `audio_url` (direct `.mp3` from the official RSS feed), `preload="metadata"`, clickable transcript timestamps, and **per-episode persistent resume** (`localStorage` `de-podcast-progress-v1` & `de-podcast-last-ep-v1`) so unfinished episodes automatically park the scrubber bar at the exact saved position across episode switches and page revisits **without auto-playing** (and mark `✓ 已听完` when finished).
- **Selection & Sentence-Click Cross-Language Alignment + Audio Seek**:
  - Clicking any sentence in `index.html` highlights the aligned DE/ZH/EN sentences AND (with `🎯 点句跳转` enabled by default) jumps audio playback directly to that sentence's start boundary (`. ! ?`). Drag-selecting text highlights and scrolls to the matching translation without interrupting playback.
- **Vocabulary List (`vocabulary`)**:
  - Placed at the end of each episode.
  - Every **noun** must include its article/gender (`der` / `die` / `das`) and plural form.
  - Every **important verb / verbal idiom** must include a practical **DE + ZH + EN example sentence** in addition to the podcast quote.
  - Every entry must include **pronunciation**: run `python3 enrich_pronunciation.py` to populate DWDS studio German dictionary MP3 (`audio_source: "dwds"`), IPA (`ipa`), local AAC `.m4a` fallback (`audio/vocab/*.m4a`, `audio_source: "tts"`) for idioms/compounds not in DWDS, and interpolated podcast context jump timestamps (`context_sec`, `context_time`).
  - Note: Watch out for Season 1 vocabulary PDFs (`folge_0X_vokabelliste_09022024.pdf`) on `goethe.de` — always verify the vocabulary matches Season 2's actual transcript!
- **Exercises & Answer Keys (`exercises`)**:
  - Every episode must include exercises (prefer official `Arbeits- und Lösungsblatt` when available; otherwise craft matching B2/C1 MCQ + Cloze Lückentext + Matching exercises) with toggleable answer keys and Chinese explanations.

## 3. Checking for New Episodes (Avoid 403 WAF)

- **Goethe-Institut `kurz & bündig`**:
  - `https://www.goethe.de/en/spr/sbp/eur/pod.html` blocks raw `curl` with `403 Forbidden`.
  - **Reliable primary source**: Official RSS feed (HTTP 200, no WAF): `https://goethe-institut.stationista.com/feeds/kurz-buendig`
  - Direct PDF assets under `https://www.goethe.de/resources/files/...` download cleanly via HTTP 200 once discovered.
- **Easy German Podcast**:
  - **Reliable primary source**: Official RSS feed (HTTP 200, direct MP3 enclosures): `https://proxyfeed.svmaudio.com/feeds/easygerman/feed.xml`
  - Metadata snapshot of Nov–Dec 2026 episodes (`#707`–`#716`) lives in `easygerman_rss_meta.json`.
- Compare discovered episodes against `episodes.json` (`channels[].episodes[]`).

## 4. Build, Verify & Auto-Deploy (CI/CD)

```bash
python3 enrich_pronunciation.py   # Populate DWDS MP3, IPA, fallback .m4a, and podcast context timestamps
python3 build.py                  # Merge data/ep_*.json -> episodes.json & rebuild standalone index.html
```

- **Cloud Deployment (`GitHub Pages`)**: Every `git push origin main` automatically triggers `.github/workflows/deploy-pages.yml`, which rebuilds `index.html`, packages `audio/` (relative paths `audio/vocab/*.m4a`), and publishes the updated reader to `https://lexwithgod.github.io/goethe-podcast/`.
- Keep all external audio/media URLs on HTTPS and all local assets on relative paths (`audio/vocab/...`) so both local `file://` opening and `https://lexwithgod.github.io/goethe-podcast/` work seamlessly.
