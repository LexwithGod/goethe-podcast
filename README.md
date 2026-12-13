# 德语播客中德英三语精读库（Goethe kurz & bündig · Easy German）

本项目持续维护多档德语播客的完整三语精读学习资料，输出为单一可离线打开的交互式 HTML 阅读器（支持左侧一键切换栏目）：
1. **歌德学院（Goethe-Institut）《kurz & bündig》** — 第二季《Sie verändern Deutschland》（15 期完整收录，B2/C1）
2. **Easy German Podcast** — *Deutsch lernen mit Muttersprachlern*（2026 年 11 月以来全部 10 期完整收录：`#707`–`#716`）

## 核心特性

- **🎧 顶部吸顶音频播放器 + 点句跳转 + 断点续播**：
  - 每期均内置官方 MP3 音频播放器（支持 `0.75x / 0.9x / 1.0x / 1.25x` 倍速、±10 秒快进/退、MP3 直链）。
  - **点击原文按句首跳转音频（`🎯 点句跳转` 默认开启）**：点击德语（或中/英译文）中的任意句子，自动按句号边界计算该句起始时间并跳转播放，同时高亮对应译文；鼠标拖选文字则仅高亮定位译文而不打断播放。
  - **切换集数 & 再次访问自动保持进度**：每期独立记忆播放进度并在左侧栏显示进度条（`⏸ MM:SS` / `✓ 已听完`）；切换回未听完的集数或重新打开页面时，音频进度条自动停在上次位置且不自动播放，点击播放或 `▶ 继续 MM:SS` 即可接着听（同时提供 `↺ 重头` 按钮）。
- **📄 中 / 德 / 英三语逐段对照**：完整保留全部 15 期逐字稿、主持/嘉宾标签、核心问题（FRAGE 1–3）、词汇讲解卡片（Worterklärung）与行号，支持三栏并排 / 逐段堆叠、任意开关语言栏自测、全文关键词搜索、深浅色模式。
- **🎯 选中德语自动高亮与定位译文**：点击或划选任意德语原文，自动高亮对应中/英译文、自动滚动对齐并弹出右下角译文浮窗。
- **📖 每期核心词汇表（含双模式发音与音标）**：名词均标注词性（`der / die / das`）及复数，重要动词与固定搭配均附带 **德 / 中 / 英三语例句** 和播客原句；每个词汇均配有 **`🔊 词典真人`（DWDS 德国国家词典录音）/ `🔊 标准发音`（本地 `.m4a`）**、国际音标（IPA）、**`🎙 听原文 (MM:SS)`** 一键跳转播客原声语境，以及例句 `🔊` 朗读。
- **✏️ 配套练习与参考答案**：包含听力理解选择、词汇完形填空、术语配对，支持一键显示/隐藏参考答案与中文解析。

## 🌐 在线云端访问（GitHub Pages 自动部署）

- **在线阅读器**：<https://lexwithgod.github.io/goethe-podcast/>（支持电脑 / 手机 / 平板浏览器直接访问，无需本地克隆）
- **CI/CD 自动部署**：每次推送到 `main` 分支后，GitHub Actions（[`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml)）会自动执行 `python3 build.py`、打包 `index.html` 与本地词汇音频 `audio/`，并发布到 GitHub Pages。

## 快速开始（本地离线 / 跨设备协作）

```bash
git clone git@github.com:LexwithGod/goethe-podcast.git
cd goethe-podcast
open index.html   # macOS（Windows 用 start index.html，Linux 用 xdg-open index.html）
```

## 目录结构

```text
goethe-podcast/
├── .github/workflows/
│   └── deploy-pages.yml # GitHub Actions CI/CD：push main 自动构建并部署到 GitHub Pages
├── index.html          # 自动生成的独立三语精读 HTML（直接用浏览器打开即可）
├── build.py            # 零依赖构建脚本：合并 data/ep_*.json & data/easygerman/ep_*.json -> episodes.json & index.html
├── enrich_pronunciation.py # 词汇双模式发音、IPA 与播客原文语境时间戳批量补齐脚本
├── episodes.json       # 合并后的全剧集数据（同时作为更新监控基线）
├── rss_meta.json       # 歌德官方播客 RSS 元数据快照（含音频 MP3 直链与时长）
├── easygerman_rss_meta.json # Easy German RSS 元数据快照
├── audio/vocab/        # 本地离线标准德语词汇发音（.m4a），随 GitHub Pages 一同部署
├── data/
│   ├── ep_01.json..ep_15.json           # 歌德学院 15 期结构化数据
│   └── easygerman/ep_707.json..ep_716.json # Easy German 10 期结构化数据
├── pdfs/               # 官方德语逐字稿 PDF 归档（Folge 1–15）
├── vocab_pdfs/         # 官方第二季 Vokabelliste PDF 归档
├── work_pdfs/          # 官方 Arbeits- und Lösungsblatt PDF 归档
├── AGENTS.md           # AI 代理跨设备零成本接管规范（工作流、偏好、Git 同步规则）
├── CONTEXT.md          # 项目完整上下文、数据结构契约与自动化监控配置
└── README.md
```

## 日常更新与跨设备同步

每次有新剧集更新或修改页面功能时：

```bash
git pull --rebase origin main
# 1. 新增 data/ep_XX.json（或修改 build.py / CONTEXT.md）
# 2. 重新构建
python3 build.py
# 3. 提交并推送，确保所有设备同步
git add -A
git commit -m "feat: add Episode XX (<Title>)"
git push origin main
```

## 官方数据源

- 歌德学院播客官网：<https://www.goethe.de/en/spr/sbp/eur/pod.html>
- 官方播客 RSS 源：<https://goethe-institut.stationista.com/feeds/kurz-buendig>
