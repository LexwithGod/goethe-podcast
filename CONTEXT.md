# Project Context & Decision Log

Last synced: 2026-12-13

## 1. Project Identity

- **Repository**: `git@github.com:LexwithGod/goethe-podcast.git` (GitHub account: `LexwithGod`, visibility: **Public**, changed from Private per user confirmation to enable GitHub Pages on Free plan)
- **Live Cloud URL (GitHub Pages)**: `https://lexwithgod.github.io/goethe-podcast/`
- **CI/CD Workflow**: `.github/workflows/deploy-pages.yml` — triggered automatically on every push to `main` (and manual `workflow_dispatch`); runs `python3 build.py`, packages `index.html`, `audio/`, and `.nojekyll` into `_site/`, and deploys via `actions/upload-pages-artifact@v3` + `actions/deploy-pages@v4`.
- **Commit Identity**: `LexwithGod <112611327+LexwithGod@users.noreply.github.com>` (GitHub email privacy enabled)
- **Local Directory (macOS)**: `/Users/bytedance/.gemini/antigravity/scratch/goethe-podcast`
- **Desktop Archive Mirror (optional, machine-local)**: `/Users/bytedance/Desktop/podcast script`

## 2. Current Coverage (15 / 15 Season 2 Episodes)

All 15 currently published episodes of Season 2 (*Sie verändern Deutschland*) are complete with:
- 521 trilingual transcript blocks (`0` missing translations)
- 15 / 15 official direct MP3 audio URLs (from `https://goethe-institut.stationista.com/feeds/kurz-buendig`)
- 357 B2/C1 vocabulary entries (all nouns with gender/plural; all important verbs/idioms with DE/ZH/EN example sentences)
- 254 exercise items with answer keys & Chinese explanations

| # | File | Title (DE) | Guest | Vocab Source | Worksheet Source |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `data/ep_01.json` | Folge 1: Gegen Hass | Josephine Ballon (HateAid) | curated (S2) | official |
| 2 | `data/ep_02.json` | Folge 2: Gerechte Blutspende | Lukas Hawrylak | curated (S2) | official |
| 3 | `data/ep_03.json` | Folge 3: Berlin, aber autofreier | Anna Baatz | curated (S2) | curated |
| 4 | `data/ep_04.json` | Folge 4: Mehr Diversität zeigen | Hassan Akkouch | curated (S2) | curated |
| 5 | `data/ep_05.json` | Folge 5: Deutsche Wälder helfen | Boris Kohnke | curated (S2) | curated |
| 6 | `data/ep_06.json` | Folge 6: Pflegenot lindern | Nina Böhmer | curated (S2) | curated |
| 7 | `data/ep_07.json` | Folge 7: Rechtsextremismus brechen | Dr. Bernd Wagner (EXIT) | official | official |
| 8 | `data/ep_08.json` | Folge 8: Minderheiten stärken | Stefan Seidler (SSW) | curated (S2) | curated |
| 9 | `data/ep_09.json` | Folge 9: Nachhaltigere Kantinen | Patrick Wodni & Philipp Stierand | curated (S2) | curated |
| 10 | `data/ep_10.json` | Folge 10: Ausbildung garantieren | Kristof Becker (DGB Jugend) | curated (S2) | curated |
| 11 | `data/ep_11.json` | Folge 11: Bundestag verkleinern | Prof. Dr. Joachim Behnke | official | curated |
| 12 | `data/ep_12.json` | Folge 12: Barrierefreiheit | Raúl Krauthausen | official | curated |
| 13 | `data/ep_13.json` | Folge 13: Vielfältigkeit stärken | Awet Tesfaiesus | official | curated |
| 14 | `data/ep_14.json` | Folge 14: Moore retten | Prof. Dr. Hans Joosten | official | curated |
| 15 | `data/ep_15.json` | Folge 15: Gegen Obdachlosigkeit | Corinna Müncho | official | curated |

### Channel 2: Easy German Podcast (`data/easygerman/ep_*.json`)

- **RSS Feed**: `https://proxyfeed.svmaudio.com/feeds/easygerman/feed.xml` (snapshot in `easygerman_rss_meta.json`, all 10 episodes published since Nov 2026 completed: `#707`–`#716`).
- **Completed (10 / 10 Nov–Dec 2026 Episodes)**:
  - `#716` (`2026-12-05`, 33:37): `data/easygerman/ep_716.json` — *Ich-Handbuch* (Cari & Janusz)
  - `#715` (`2026-12-01`, 34:24): `data/easygerman/ep_715.json` — *Berlin ist nicht Deutschland* (Cari & Manuel)
  - `#714` (`2026-11-28`, 30:26): `data/easygerman/ep_714.json` — *Die Jagd nach dem perfekten Tag* (Cari & Manuel)
  - `#713` (`2026-11-24`, 33:22): `data/easygerman/ep_713.json` — *Außen hui, innen pfui* (Manuel & Erik)
  - `#712` (`2026-11-21`, 30:26): `data/easygerman/ep_712.json` — *Die meisten Unfälle passieren im Haushalt* (Cari & Manuel)
  - `#711` (`2026-11-17`, 32:34): `data/easygerman/ep_711.json` — *In Fahrt kommen* (Cari & Janusz)
  - `#710` (`2026-11-14`, 30:59): `data/easygerman/ep_710.json` — *Warum lebt Manuel so ordentlich?* (Cari & Manuel)
  - `#709` (`2026-11-10`, 34:04): `data/easygerman/ep_709.json` — *Unfreundlichkeitstrainings bei Aldi* (Cari & Manuel)
  - `#708` (`2026-11-07`, 32:20): `data/easygerman/ep_708.json` — *So hilft eine Hebamme* (Cari & Izabela)
  - `#707` (`2026-11-03`, 30:25): `data/easygerman/ep_707.json` — *Mit dem System befreundet* (Cari & Ivanka)

## 3. Data Schema (`data/ep_XX.json`)

Each episode file in `data/ep_XX.json` must follow this schema:
- Metadata: `id`, `number`, `season_motto`, `title_de`, `title_zh`, `title_en`, `host`, `guest`, `duration`, `pub_date`, `audio_url`, `episode_link`, `source_pdf`, `vocab_source`, `worksheet_source`, `added_at`, `summary_zh`, `summary_en`
- `blocks[]`:
  - Text block: `{ type: "jingle"|"host"|"guest"|"question"|"vocab"|"footnote", speaker?, term?, lines, de, zh, en }`
  - Timestamp divider: `{ type: "timestamp", lines, time: "MM:SS" }`
- `vocabulary[]`:
  - `{ word, pos, article, plural, meaning_de, meaning_zh, meaning_en, quote_de, example_de, example_zh, example_en, ipa?, audio_url, audio_source ("dwds"|"tts"), context_sec?, context_time? }`
- `exercises`:
  - `{ source_note, sections: [{ title_de, title_zh, type: "mcq"|"cloze"|"matching"|"open", word_bank?, items: [...] }] }`

## 4. Weekly Update Monitoring Automation

- **Schedule**: Every Monday at 09:00 (`CRON_TZ=Asia/Shanghai 0 9 * * 1`)
- **Sidecar Name**: `Goethe Podcast Weekly Monitor` (`goethe-podcast-monitor`)
- **Behavior**: Checks `https://goethe-institut.stationista.com/feeds/kurz-buendig` and `https://www.goethe.de/en/spr/sbp/eur/pod.html` against `episodes.json`. When a new episode is published, notifies the user in Chinese and offers to download, translate, rebuild `index.html`, and push to GitHub.
- **Re-creating on a new machine**: Configure a scheduled automation with cron `CRON_TZ=Asia/Shanghai 0 9 * * 1` pointing at the cloned repository directory.

## 5. Changelog

- **2026-12-13 (GitHub Actions CI/CD → GitHub Pages Cloud Deployment)**:
  - Added `.github/workflows/deploy-pages.yml` to automatically build (`python3 build.py`) and deploy `index.html` + `audio/` to GitHub Pages on every push to `main` (and `workflow_dispatch`).
  - Changed `LexwithGod/goethe-podcast` visibility from Private to Public per user confirmation, enabled GitHub Pages with Source = **GitHub Actions**, and verified live cloud access at `https://lexwithgod.github.io/goethe-podcast/`.
- **2026-12-13 (Easy German Nov 2026 Complete: `#707`–`#713` Added)**:
  - Batch-transcribed on Apple Metal GPU (`faster-whisper` batched 28s clips), translated (DE/ZH/EN), enriched (DWDS studio MP3 + Wiktionary IPA + local `.m4a` + 100% ASR context jumps), and added all remaining 7 November 2026 Easy German episodes (`#707`–`#713`). Total archive now spans **25 full episodes** (Goethe: 15, Easy German: 10).
- **2026-12-13 (Sentence-Level Audio Seek & Persistent Resume)**:
  - Added sentence-boundary click-to-seek (`🎯 点句跳转`, ON by default) in `build.py` / `index.html`: clicking any sentence in either channel (Goethe or Easy German) automatically computes that sentence's start timestamp (interpolated per sentence ending `. ! ?` within ASR `start_sec` blocks or Goethe `[Zeit: MM:SS]` anchors) and jumps/plays the audio right from the beginning of that sentence while highlighting the aligned DE/ZH/EN translation (drag-selecting text still aligns without interrupting audio).
  - Added per-episode persistent playback progress in `localStorage` (`de-podcast-progress-v1` + `de-podcast-last-ep-v1`): saves playback position continuously (`timeupdate`, `pause`, `seeked`, channel/episode switch, re-render, and `beforeunload`/`visibilitychange`), displays sidebar progress bars (`⏸ MM:SS` / `✓ 已听完`), remembers the last visited episode per channel, and automatically restores the scrubber bar to the saved position **without auto-playing** on episode/channel switch (plus `▶ 继续 MM:SS` & `↺ 重头` controls in the audio bar).
- **2026-12-08 (Easy German Channel)**:
  - Upgraded `build.py` and `index.html` to a multi-podcast reader with a sidebar channel switcher (`歌德 · kurz & bündig` + `Easy German`) and clickable per-paragraph `▶ MM:SS` audio jump buttons.
  - Upgraded `enrich_pronunciation.py` to support recursive multi-channel incremental enrichment and direct ASR `[MM:SS]` podcast context jumps.
  - Transcribed (via local Apple Metal `faster-whisper`), translated (DE/ZH/EN), enriched (DWDS MP3 + IPA + local `.m4a` + context jumps), and added the first 3 Easy German episodes (`#714`, `#715`, `#716`); 7 earlier Nov 2026 episodes (`#707`–`#713`) are cataloged in `easygerman_rss_meta.json` ready for batch expansion.
  - Expanded weekly Monday 09:00 monitor (`Goethe Podcast Weekly Monitor`) to track both Goethe `kurz & bündig` and Easy German RSS feeds.
- **2026-12-08**:
  - Added full vocabulary pronunciation support across all 15 episodes (357/357 entries): 220 DWDS studio German dictionary MP3s, 137 local `audio/vocab/*.m4a` German AAC recordings (2.0 MB total), 177 IPA transcriptions, 329 podcast original-context audio jump buttons (`🎙 听原文`), and per-example-sentence `🔊` playback via `enrich_pronunciation.py` + `build.py`.
- **2026-12-07**:
  - Initialized full Season 2 archive (Episodes 1–15) with trilingual transcripts, sticky audio player + clickable timestamps, sentence-level selection alignment, 357 vocabulary cards, and 254 exercises.
  - Configured GitHub SSH authentication (`LexwithGod`) and initialized this Git repository with `AGENTS.md` and `CONTEXT.md` for zero-cost cross-device onboarding.
