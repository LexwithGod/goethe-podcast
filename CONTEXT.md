# Project Context & Decision Log

Last synced: 2026-12-07

## 1. Project Identity

- **Repository**: `git@github.com:LexwithGod/goethe-podcast.git` (GitHub account: `LexwithGod`)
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

- **2026-12-08**:
  - Added full vocabulary pronunciation support across all 15 episodes (357/357 entries): 220 DWDS studio German dictionary MP3s, 137 local `audio/vocab/*.m4a` German AAC recordings (2.0 MB total), 177 IPA transcriptions, 329 podcast original-context audio jump buttons (`🎙 听原文`), and per-example-sentence `🔊` playback via `enrich_pronunciation.py` + `build.py`.
- **2026-12-07**:
  - Initialized full Season 2 archive (Episodes 1–15) with trilingual transcripts, sticky audio player + clickable timestamps, sentence-level selection alignment, 357 vocabulary cards, and 254 exercises.
  - Configured GitHub SSH authentication (`LexwithGod`) and initialized this Git repository with `AGENTS.md` and `CONTEXT.md` for zero-cost cross-device onboarding.
