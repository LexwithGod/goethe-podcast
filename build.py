#!/usr/bin/env python3
"""
Merges data/ep_*.json (if present) into episodes.json and builds the standalone
trilingual (DE / ZH / EN) HTML reader with:
  - Top sticky audio player with playback speed & clickable transcript timestamps
  - Sentence-level selection & click cross-language highlighting & auto-scroll matching
  - Vocabulary table with noun genders/plurals & verb example sentences
  - Interactive exercises (MCQ, Cloze, Matching) with toggleable answer keys

Usage: python3 build.py
"""
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_PATH = BASE_DIR / "episodes.json"
OUT_PATH = BASE_DIR / "index.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>kurz &amp; bündig — 歌德学院德语播客中德英三语精读</title>
  <style>
    :root {
      --bg: #f8fafc;
      --surface: #ffffff;
      --surface-alt: #f1f5f9;
      --border: #e2e8f0;
      --text: #1e293b;
      --text-muted: #64748b;
      --accent: #7a9a01;
      --accent-soft: #f2f7dc;
      --accent-dark: #556b00;
      --host-bg: #eff6ff;
      --host-text: #1d4ed8;
      --guest-bg: #fef3c7;
      --guest-text: #b45309;
      --vocab-bg: #ecfdf5;
      --vocab-border: #10b981;
      --question-bg: #1e293b;
      --question-text: #ffffff;
      --highlight: #fef08a;
      --match-bg: #dbeafe;
      --match-border: #3b82f6;
      --match-de-bg: #fef9c3;
      --match-de-border: #eab308;
      --ok-bg: #dcfce7;
      --ok-text: #166534;
      --err-bg: #fee2e2;
      --err-text: #991b1b;
      --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
      --font-size: 15.5px;
    }

    [data-theme="dark"] {
      --bg: #0f172a;
      --surface: #1e293b;
      --surface-alt: #273549;
      --border: #334155;
      --text: #e2e8f0;
      --text-muted: #94a3b8;
      --accent: #a3cc00;
      --accent-soft: #263109;
      --accent-dark: #bef264;
      --host-bg: #1e3a5f;
      --host-text: #93c5fd;
      --guest-bg: #451a03;
      --guest-text: #fcd34d;
      --vocab-bg: #064e3b;
      --vocab-border: #34d399;
      --question-bg: #334155;
      --question-text: #f8fafc;
      --highlight: #854d0e;
      --match-bg: #1e3a8a;
      --match-border: #60a5fa;
      --match-de-bg: #422006;
      --match-de-border: #facc15;
      --ok-bg: #14532d;
      --ok-text: #bbf7d0;
      --err-bg: #7f1d1d;
      --err-text: #fecaca;
      --shadow: 0 1px 3px rgba(0, 0, 0, 0.35);
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }

    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.72;
      font-size: var(--font-size);
      transition: background 0.2s, color 0.2s;
    }

    .app {
      display: grid;
      grid-template-columns: 300px 1fr;
      min-height: 100vh;
    }

    /* Sidebar */
    .sidebar {
      background: var(--surface);
      border-right: 1px solid var(--border);
      padding: 18px 14px;
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .brand {
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }

    .brand-badge {
      display: inline-block;
      background: var(--accent);
      color: #fff;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      padding: 2px 8px;
      border-radius: 999px;
      margin-bottom: 6px;
    }

    .brand h1 {
      margin: 0;
      font-size: 18px;
      line-height: 1.3;
    }

    .brand p {
      margin: 4px 0 0;
      font-size: 12px;
      color: var(--text-muted);
    }

    .channel-switcher {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 6px;
      background: var(--surface-alt);
      padding: 4px;
      border-radius: 10px;
    }

    .channel-btn {
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-muted);
      border-radius: 8px;
      padding: 7px 6px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      text-align: center;
      line-height: 1.25;
      transition: all 0.15s ease;
    }
    .channel-btn:hover { color: var(--text); }
    .channel-btn.active {
      background: var(--surface);
      color: var(--accent-dark);
      border-color: var(--accent);
      box-shadow: var(--shadow);
    }
    .channel-btn .ch-cnt {
      display: block;
      font-size: 10.5px;
      font-weight: 500;
      color: var(--text-muted);
      margin-top: 2px;
    }

    .block-ts-btn {
      border: 1px solid var(--border);
      background: var(--surface-alt);
      color: var(--accent-dark);
      border-radius: 999px;
      padding: 1px 8px;
      font-size: 11.5px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      cursor: pointer;
    }
    .block-ts-btn:hover {
      background: var(--accent-soft);
      border-color: var(--accent);
    }

    .episode-list-title {
      font-size: 11.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      margin: 0 0 6px 4px;
    }

    .episode-list {
      display: flex;
      flex-direction: column;
      gap: 6px;
      flex: 1;
    }

    .episode-item {
      text-align: left;
      width: 100%;
      background: transparent;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 9px 11px;
      cursor: pointer;
      color: var(--text);
      transition: all 0.15s ease;
    }

    .episode-item:hover { background: var(--surface-alt); }
    .episode-item.active {
      background: var(--accent-soft);
      border-color: var(--accent);
    }

    .episode-item .ep-num {
      font-size: 11px;
      font-weight: 700;
      color: var(--accent-dark);
      display: flex;
      justify-content: space-between;
    }

    .episode-item .ep-title {
      font-weight: 600;
      font-size: 13.5px;
      margin: 2px 0;
    }

    .episode-item .ep-sub {
      font-size: 11.5px;
      color: var(--text-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .ep-progress-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      margin-top: 5px;
      font-size: 11px;
      color: var(--accent-dark);
    }
    .ep-progress-row.done { color: var(--ok-text); }
    .ep-progress-track {
      flex: 1;
      height: 4px;
      border-radius: 999px;
      background: var(--border);
      overflow: hidden;
    }
    .ep-progress-fill {
      height: 100%;
      background: var(--accent);
      border-radius: 999px;
    }

    .resume-pill {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      background: var(--accent-soft);
      border: 1px solid var(--accent);
      color: var(--accent-dark);
      border-radius: 999px;
      padding: 3px 10px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .resume-pill:hover {
      background: var(--accent);
      color: #fff;
    }

    .sidebar-footer {
      border-top: 1px solid var(--border);
      padding-top: 10px;
      font-size: 12px;
      color: var(--text-muted);
    }

    .sidebar-footer a {
      color: var(--accent-dark);
      text-decoration: none;
    }
    .sidebar-footer a:hover { text-decoration: underline; }

    /* Main */
    .main {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }

    .toolbar {
      position: sticky;
      top: 0;
      z-index: 30;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 10px 22px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      box-shadow: var(--shadow);
    }

    .search-box { flex: 1 1 200px; }
    .search-box input {
      width: 100%;
      padding: 7px 12px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 14px;
      outline: none;
    }
    .search-box input:focus { border-color: var(--accent); }

    .btn-group {
      display: inline-flex;
      gap: 3px;
      background: var(--surface-alt);
      padding: 3px;
      border-radius: 8px;
    }

    .btn {
      border: none;
      background: transparent;
      color: var(--text-muted);
      padding: 5px 9px;
      border-radius: 6px;
      font-size: 12.5px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.15s;
    }
    .btn:hover { color: var(--text); }
    .btn.active {
      background: var(--surface);
      color: var(--text);
      box-shadow: var(--shadow);
      font-weight: 600;
    }

    .content {
      max-width: 1360px;
      width: 100%;
      margin: 0 auto;
      padding: 22px 26px 80px;
    }

    /* Episode Header + Audio Player */
    .ep-header {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px 24px;
      margin-bottom: 18px;
      box-shadow: var(--shadow);
    }

    .ep-titles h2 {
      margin: 0;
      font-size: 23px;
      line-height: 1.3;
    }

    .ep-titles .ep-titles-sub {
      margin-top: 4px;
      color: var(--text-muted);
      font-size: 14.5px;
    }

    .ep-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 12px;
    }

    .meta-pill {
      font-size: 12px;
      padding: 3px 10px;
      border-radius: 999px;
      background: var(--surface-alt);
      color: var(--text-muted);
    }

    .ep-summary {
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px dashed var(--border);
      font-size: 14px;
      color: var(--text-muted);
    }

    /* Sticky Audio Bar */
    .audio-card {
      position: sticky;
      top: 56px;
      z-index: 25;
      background: var(--surface);
      border: 1px solid var(--accent);
      border-radius: 12px;
      padding: 12px 16px;
      margin-bottom: 16px;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 12px;
    }

    .audio-label {
      font-size: 12.5px;
      font-weight: 700;
      color: var(--accent-dark);
      white-space: nowrap;
    }

    .audio-card audio {
      flex: 1 1 280px;
      height: 36px;
      min-width: 220px;
    }

    .audio-controls {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }

    .mini-btn {
      border: 1px solid var(--border);
      background: var(--surface-alt);
      color: var(--text);
      border-radius: 6px;
      padding: 4px 8px;
      font-size: 12px;
      cursor: pointer;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .mini-btn:hover { border-color: var(--accent); color: var(--accent-dark); }
    .mini-btn.active {
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }

    /* Section Tabs */
    .section-nav {
      display: flex;
      gap: 8px;
      margin-bottom: 16px;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
    }

    .nav-pills {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }

    .nav-pill {
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      padding: 7px 14px;
      border-radius: 999px;
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
      transition: all 0.15s;
    }
    .nav-pill:hover { border-color: var(--accent); color: var(--accent-dark); }
    .nav-pill.active {
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }

    .align-tip {
      font-size: 12px;
      color: var(--text-muted);
    }

    /* Transcript */
    .col-headers {
      display: grid;
      gap: 16px;
      padding: 8px 18px;
      margin-bottom: 8px;
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-muted);
    }
    .layout-stacked .col-headers { display: none; }

    .blocks {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .block-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 15px 18px;
      box-shadow: var(--shadow);
      transition: border-color 0.2s, box-shadow 0.2s;
    }

    .block-card.block-focused {
      border-color: var(--match-border);
      box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.16);
    }

    .block-meta {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 9px;
      gap: 8px;
    }

    .speaker-tag {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      font-weight: 700;
      padding: 2px 10px;
      border-radius: 999px;
    }
    .speaker-host { background: var(--host-bg); color: var(--host-text); }
    .speaker-guest { background: var(--guest-bg); color: var(--guest-text); }
    .speaker-vocab { background: var(--vocab-border); color: #fff; }

    .line-ref {
      font-size: 11.5px;
      color: var(--text-muted);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }
    .hide-lines .line-ref { display: none; }

    .tri-grid { display: grid; gap: 18px; }
    .layout-stacked .tri-grid {
      grid-template-columns: 1fr !important;
      gap: 10px;
    }

    .lang-cell { min-width: 0; }
    .lang-label {
      display: none;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.05em;
      color: var(--text-muted);
      margin-bottom: 2px;
    }
    .layout-stacked .lang-label { display: block; }
    .lang-de { font-weight: 500; }
    .lang-en { color: var(--text-muted); }

    /* Interactive aligned sentences */
    .sent {
      border-radius: 4px;
      padding: 1px 2px;
      transition: background 0.15s ease, box-shadow 0.15s ease;
      cursor: pointer;
    }
    .sent:hover {
      background: rgba(122, 154, 1, 0.12);
    }
    .sent.sent-active-src {
      background: var(--match-de-bg);
      box-shadow: inset 0 -2px 0 var(--match-de-border);
    }
    .sent.sent-active-target {
      background: var(--match-bg);
      box-shadow: inset 0 -2px 0 var(--match-border);
    }

    .block-question {
      background: var(--question-bg);
      color: var(--question-text);
      border-color: var(--question-bg);
    }
    .block-question .lang-en,
    .block-question .line-ref,
    .block-question .lang-label { color: #cbd5e1; }
    .block-question .sent.sent-active-src { background: rgba(250, 204, 21, 0.25); }
    .block-question .sent.sent-active-target { background: rgba(96, 165, 250, 0.28); }

    .block-vocab {
      background: var(--vocab-bg);
      border-left: 4px solid var(--vocab-border);
    }

    .block-jingle, .block-footnote {
      background: var(--surface-alt);
      border-style: dashed;
      font-size: 13.5px;
      color: var(--text-muted);
    }

    .timestamp-divider {
      display: flex;
      align-items: center;
      gap: 12px;
      margin: 6px 0;
      color: var(--text-muted);
      font-size: 12px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }
    .timestamp-divider::before,
    .timestamp-divider::after {
      content: "";
      flex: 1;
      height: 1px;
      background: var(--border);
    }
    .ts-jump {
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--accent-dark);
      border-radius: 999px;
      padding: 2px 10px;
      font-size: 12px;
      font-family: inherit;
      cursor: pointer;
    }
    .ts-jump:hover {
      background: var(--accent-soft);
      border-color: var(--accent);
    }
    .hide-lines .timestamp-divider { display: none; }

    /* Vocabulary Section */
    .section-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 22px 24px;
      margin-top: 28px;
      box-shadow: var(--shadow);
    }

    .section-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }

    .section-header h3 {
      margin: 0;
      font-size: 19px;
    }

    .vocab-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
      gap: 14px;
    }

    .vocab-item {
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 14px 16px;
      background: var(--bg);
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .vocab-top {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
    }

    .vocab-word {
      font-size: 16px;
      font-weight: 700;
      color: var(--text);
    }

    .vocab-pron {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 6px;
      margin: 2px 0 4px;
    }

    .vocab-ipa {
      font-family: "Charis SIL", "Doulos SIL", "Lucida Grande", "Segoe UI", ui-monospace, monospace;
      font-size: 13px;
      color: var(--text-muted);
      background: var(--surface-alt);
      padding: 1px 7px;
      border-radius: 6px;
    }

    .pron-btn {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      border-radius: 999px;
      padding: 2px 9px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .pron-btn:hover {
      border-color: var(--accent);
      color: var(--accent-dark);
      background: var(--accent-soft);
    }
    .pron-btn.playing {
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }
    .pron-btn.ctx-btn {
      color: var(--host-text);
      background: var(--host-bg);
      border-color: transparent;
    }
    .pron-btn.ctx-btn:hover {
      border-color: var(--match-border);
    }

    .ex-speak-btn {
      border: none;
      background: transparent;
      cursor: pointer;
      font-size: 13px;
      padding: 0 4px;
      vertical-align: middle;
      opacity: 0.75;
    }
    .ex-speak-btn:hover { opacity: 1; }

    .pos-badge {
      font-size: 11px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--surface-alt);
      color: var(--text-muted);
    }
    .pos-m { background: #dbeafe; color: #1d4ed8; }
    .pos-f { background: #fce7f3; color: #be185d; }
    .pos-n { background: #dcfce7; color: #15803d; }
    .pos-v { background: #fef3c7; color: #b45309; }
    [data-theme="dark"] .pos-m { background: #1e3a8a; color: #93c5fd; }
    [data-theme="dark"] .pos-f { background: #831843; color: #f9a8d4; }
    [data-theme="dark"] .pos-n { background: #14532d; color: #86efac; }
    [data-theme="dark"] .pos-v { background: #78350f; color: #fde68a; }

    .vocab-meaning-zh { font-weight: 600; color: var(--text); font-size: 14.5px; }
    .vocab-meaning-en { font-size: 13px; color: var(--text-muted); }
    .vocab-meaning-de { font-size: 13px; color: var(--text-muted); font-style: italic; }

    .vocab-quote {
      font-size: 12.5px;
      color: var(--text-muted);
      border-left: 3px solid var(--border);
      padding-left: 8px;
      margin-top: 2px;
    }

    .vocab-example {
      margin-top: 4px;
      padding: 8px 10px;
      border-radius: 8px;
      background: var(--accent-soft);
      font-size: 13px;
    }
    .vocab-example .ex-de { font-weight: 600; color: var(--text); }
    .vocab-example .ex-tr { color: var(--text-muted); font-size: 12.5px; }

    /* Exercises Section */
    .ex-section {
      margin-bottom: 24px;
      padding-bottom: 18px;
      border-bottom: 1px dashed var(--border);
    }
    .ex-section:last-child { border-bottom: none; margin-bottom: 0; }
    .ex-section h4 {
      margin: 0 0 12px;
      font-size: 16px;
    }

    .word-bank {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      padding: 10px 12px;
      border-radius: 9px;
      background: var(--surface-alt);
      margin-bottom: 14px;
    }
    .wb-chip {
      font-size: 13px;
      font-weight: 600;
      padding: 3px 10px;
      border-radius: 999px;
      background: var(--surface);
      border: 1px solid var(--border);
    }

    .ex-item {
      padding: 12px 14px;
      border: 1px solid var(--border);
      border-radius: 10px;
      margin-bottom: 10px;
      background: var(--bg);
    }

    .ex-prompt { font-weight: 600; margin-bottom: 6px; }
    .ex-prompt-zh { font-size: 13px; color: var(--text-muted); font-weight: 400; margin-left: 6px; }

    .ex-options {
      display: flex;
      flex-direction: column;
      gap: 6px;
      margin-top: 8px;
    }

    .ex-opt {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      padding: 6px 10px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--surface);
      cursor: pointer;
      font-size: 14px;
    }
    .ex-opt:hover { border-color: var(--accent); }
    .ex-opt input { margin-top: 4px; }

    .cloze-input {
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 3px 8px;
      font-size: 14px;
      background: var(--surface);
      color: var(--text);
      width: 170px;
      margin: 0 4px;
    }

    .ex-answer {
      display: none;
      margin-top: 8px;
      padding: 8px 12px;
      border-radius: 8px;
      background: var(--ok-bg);
      color: var(--ok-text);
      font-size: 13.5px;
    }
    .show-answers .ex-answer { display: block; }

    .match-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }
    .match-table th, .match-table td {
      border: 1px solid var(--border);
      padding: 8px 10px;
      text-align: left;
      vertical-align: top;
    }
    .match-table th { background: var(--surface-alt); }

    /* Floating selection match toast */
    .match-toast {
      position: fixed;
      bottom: 20px;
      right: 24px;
      max-width: 440px;
      background: var(--surface);
      border: 1px solid var(--match-border);
      border-radius: 12px;
      padding: 12px 15px;
      box-shadow: 0 10px 25px rgba(15, 23, 42, 0.18);
      z-index: 50;
      display: none;
      font-size: 13.5px;
    }
    .match-toast.visible { display: block; }
    .match-toast-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 11.5px;
      font-weight: 700;
      color: var(--match-border);
      margin-bottom: 6px;
    }
    .match-toast-close {
      border: none;
      background: transparent;
      color: var(--text-muted);
      cursor: pointer;
      font-size: 15px;
      line-height: 1;
    }
    .match-toast-zh { font-weight: 600; margin-bottom: 4px; }
    .match-toast-en { color: var(--text-muted); font-size: 12.5px; }

    mark {
      background: var(--highlight);
      color: inherit;
      padding: 0 2px;
      border-radius: 3px;
    }

    .empty-state {
      text-align: center;
      padding: 40px 20px;
      color: var(--text-muted);
    }

    @media (max-width: 960px) {
      .app { grid-template-columns: 1fr; }
      .sidebar {
        position: static;
        height: auto;
        border-right: none;
        border-bottom: 1px solid var(--border);
      }
      .audio-card { top: 0; }
      .col-headers { display: none !important; }
      .tri-grid { grid-template-columns: 1fr !important; }
      .lang-label { display: block !important; }
      .vocab-grid { grid-template-columns: 1fr; }
      .content { padding: 14px 12px 60px; }
    }

    @media print {
      .sidebar, .toolbar, .audio-card, .section-nav, .match-toast { display: none !important; }
      .app { display: block; }
      .block-card, .vocab-item, .ex-item { break-inside: avoid; box-shadow: none; }
      .ex-answer { display: block !important; }
    }
  </style>
</head>
<body>
  <div class="app">
    <aside class="sidebar">
      <div class="channel-switcher" id="channel-switcher" aria-label="播客栏目切换"></div>
      <div class="brand">
        <span class="brand-badge" id="brand-badge">Goethe-Institut</span>
        <h1 id="podcast-title">kurz &amp; bündig</h1>
        <p id="podcast-sub"></p>
      </div>
      <div>
        <div class="episode-list-title">已收录剧集 (<span id="ep-count">0</span>)</div>
        <div class="episode-list" id="episode-list"></div>
      </div>
      <div class="sidebar-footer">
        <div>上次更新：<span id="last-updated"></span></div>
        <div style="margin-top:4px;">
          <a id="source-link" href="#" target="_blank" rel="noopener">前往播客官网 ↗</a>
        </div>
      </div>
    </aside>

    <main class="main">
      <div class="toolbar">
        <div class="search-box">
          <input type="search" id="search-input" placeholder="搜索本期德语、中文、英文或词汇…" />
        </div>

        <div class="btn-group" aria-label="语言显示切换">
          <button class="btn active" data-lang="de">DE 德语</button>
          <button class="btn active" data-lang="zh">ZH 中文</button>
          <button class="btn active" data-lang="en">EN English</button>
        </div>

        <div class="btn-group" aria-label="布局模式">
          <button class="btn active" id="btn-columns">三栏对照</button>
          <button class="btn" id="btn-stacked">逐段堆叠</button>
        </div>

        <div class="btn-group" aria-label="辅助显示">
          <button class="btn active" id="btn-lines">行号/时间</button>
          <button class="btn" id="btn-font-dec" title="缩小字号">A-</button>
          <button class="btn" id="btn-font-inc" title="放大字号">A+</button>
          <button class="btn" id="btn-theme" title="切换深浅色模式">🌙</button>
        </div>
      </div>

      <div class="content" id="content-root"></div>
    </main>
  </div>

  <div class="match-toast" id="match-toast" role="status" aria-live="polite">
    <div class="match-toast-head">
      <span id="match-toast-title">🎯 已匹配对应译文</span>
      <button class="match-toast-close" id="match-toast-close" title="关闭">×</button>
    </div>
    <div class="match-toast-zh" id="match-toast-zh"></div>
    <div class="match-toast-en" id="match-toast-en"></div>
  </div>

  <script id="podcast-data" type="application/json">__PODCAST_DATA__</script>
  <script>
    const DATA = JSON.parse(document.getElementById("podcast-data").textContent);
    const CHANNELS = (DATA.channels && DATA.channels.length)
      ? DATA.channels
      : [{ id: "goethe", badge: "Goethe-Institut", short_name: "歌德 · kurz & bündig", ...DATA.podcast, episodes: DATA.episodes || [] }];

    const PROGRESS_KEY = "de-podcast-progress-v1";
    const LAST_EP_KEY = "de-podcast-last-ep-v1";

    function loadAllProgress() {
      try { return JSON.parse(localStorage.getItem(PROGRESS_KEY) || "{}"); }
      catch { return {}; }
    }
    function saveAllProgress(map) {
      try { localStorage.setItem(PROGRESS_KEY, JSON.stringify(map)); } catch {}
    }
    function getEpProgress(epId) {
      if (!epId) return null;
      return loadAllProgress()[epId] || null;
    }
    function setEpProgress(epId, patch) {
      if (!epId) return;
      const map = loadAllProgress();
      map[epId] = { ...(map[epId] || {}), ...patch, updatedAt: Date.now() };
      saveAllProgress(map);
    }
    function loadLastEpMap() {
      try { return JSON.parse(localStorage.getItem(LAST_EP_KEY) || "{}"); }
      catch { return {}; }
    }
    function saveLastEp(channelId, epId) {
      if (!channelId || !epId) return;
      const map = loadLastEpMap();
      map[channelId] = epId;
      try { localStorage.setItem(LAST_EP_KEY, JSON.stringify(map)); } catch {}
    }

    const savedCh = localStorage.getItem("goethe-pod-channel");
    const initChannel = CHANNELS.find(c => c.id === savedCh) || CHANNELS[0];
    const savedEpId = loadLastEpMap()[initChannel?.id];
    const initEp = (initChannel?.episodes || []).find(e => e.id === savedEpId) || initChannel?.episodes?.[0];

    const state = {
      channelId: initChannel?.id || "goethe",
      episodeId: initEp?.id || null,
      langs: { de: true, zh: true, en: true },
      layout: "columns",
      showLines: true,
      clickToSeek: localStorage.getItem("de-podcast-click-seek") !== "false",
      showAnswers: false,
      search: "",
      fontSize: 15.5,
      playbackRate: parseFloat(localStorage.getItem("de-podcast-rate") || "1.0") || 1.0,
      theme: localStorage.getItem("goethe-pod-theme") || "light"
    };

    let audioSession = { epId: null, resumeApplied: true, pendingSec: 0 };
    let currentEpTimeline = [];
    let pendingAutoPlayOnRender = false;

    function getActiveChannel() {
      return CHANNELS.find(c => c.id === state.channelId) || CHANNELS[0];
    }

    function getActiveEpisode() {
      const ch = getActiveChannel();
      return (ch?.episodes || []).find(e => e.id === state.episodeId) || ch?.episodes?.[0] || null;
    }

    if (state.theme === "dark") {
      document.documentElement.setAttribute("data-theme", "dark");
    }

    function escapeHtml(str) {
      return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function highlight(text, query) {
      const safe = escapeHtml(text);
      if (!query) return safe;
      const escapedQ = query.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      return safe.replace(new RegExp(`(${escapedQ})`, "gi"), "<mark>$1</mark>");
    }

    function splitSentences(text, lang) {
      if (!text) return [];
      const trimmed = String(text).trim();
      if (!trimmed) return [];
      if (lang === "zh") {
        // Split Chinese on 。！？ while keeping closing quotes/brackets attached
        const parts = trimmed.match(/[^。！？]+[。！？]+[”’」』）)]*|[^。！？]+$/g);
        return parts ? parts.map(s => s.trim()).filter(Boolean) : [trimmed];
      }
      // German / English: avoid splitting common abbreviations & ordinal numbers
      const protectedText = trimmed
        .replace(/\b(z\.\s*B|u\.\s*a|d\.\s*h|bzw|Dr|Prof|Nr|ca|usw|etc|Mr|Ms|Mrs|St|e\.\s*V|S)\./g, "$1\u0001")
        .replace(/(\b\d{1,2})\.(?=\s+[A-ZÄÖÜa-zäöü])/g, "$1\u0001");
      const raw = protectedText.match(/[^.!?]+(?:[.!?]+["”'»)]*|$)/g);
      if (!raw) return [trimmed];
      return raw.map(s => s.replace(/\u0001/g, ".").trim()).filter(Boolean);
    }

    function mapSentenceRange(srcStart, srcEnd, srcLen, dstLen) {
      if (dstLen <= 0) return [0, 0];
      if (srcLen <= 1) return [0, dstLen - 1];
      const dstStart = Math.min(dstLen - 1, Math.floor((srcStart * dstLen) / srcLen));
      const dstEnd = Math.min(dstLen - 1, Math.max(dstStart, Math.ceil(((srcEnd + 1) * dstLen) / srcLen) - 1));
      return [dstStart, dstEnd];
    }

    function clearAlignmentHighlights() {
      document.querySelectorAll(".sent-active-src, .sent-active-target").forEach(el => {
        el.classList.remove("sent-active-src", "sent-active-target");
      });
      document.querySelectorAll(".block-focused").forEach(el => {
        el.classList.remove("block-focused");
      });
    }

    function highlightAligned(blockIdx, srcLang, startIdx, endIdx, shouldScroll, jumpedSec = null) {
      clearAlignmentHighlights();
      const card = document.querySelector(`.block-card[data-block-idx="${blockIdx}"]`);
      if (!card) return;
      card.classList.add("block-focused");

      const srcSents = card.querySelectorAll(`.lang-cell[data-lang="${srcLang}"] .sent`);
      const srcLen = srcSents.length;
      if (!srcLen) return;

      for (let i = startIdx; i <= endIdx; i++) {
        if (srcSents[i]) srcSents[i].classList.add("sent-active-src");
      }

      const matchedTexts = { zh: [], en: [] };
      let firstTargetEl = null;

      ["de", "zh", "en"].forEach(lang => {
        if (lang === srcLang) return;
        const dstSents = card.querySelectorAll(`.lang-cell[data-lang="${lang}"] .sent`);
        if (!dstSents.length) return;
        const [dStart, dEnd] = mapSentenceRange(startIdx, endIdx, srcLen, dstSents.length);
        for (let j = dStart; j <= dEnd; j++) {
          if (dstSents[j]) {
            dstSents[j].classList.add("sent-active-target");
            if (!firstTargetEl && lang === "zh") firstTargetEl = dstSents[j];
            if (matchedTexts[lang]) matchedTexts[lang].push(dstSents[j].textContent);
          }
        }
      });

      // Fallback from DATA if ZH or EN column is currently hidden
      const ep = getActiveEpisode();
      const blk = ep?.blocks?.[blockIdx];
      if (blk) {
        ["zh", "en"].forEach(lang => {
          if (matchedTexts[lang].length === 0 && blk[lang]) {
            const arr = splitSentences(blk[lang], lang);
            const [dStart, dEnd] = mapSentenceRange(startIdx, endIdx, srcLen, arr.length);
            matchedTexts[lang] = arr.slice(dStart, dEnd + 1);
          }
        });
      }

      if (shouldScroll && firstTargetEl) {
        const rect = firstTargetEl.getBoundingClientRect();
        const inView = rect.top >= 120 && rect.bottom <= window.innerHeight - 60;
        if (!inView) {
          firstTargetEl.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      }

      if (srcLang === "de" && (matchedTexts.zh.length || matchedTexts.en.length)) {
        const toast = document.getElementById("match-toast");
        const tsBadge = jumpedSec != null ? ` · ▶ ${formatMMSS(jumpedSec)}` : "";
        document.getElementById("match-toast-title").textContent =
          `🎯 已定位对应译文（段落 #${blockIdx + 1}${tsBadge}）`;
        document.getElementById("match-toast-zh").textContent = matchedTexts.zh.join(" ");
        document.getElementById("match-toast-en").textContent = matchedTexts.en.join(" ");
        toast.classList.add("visible");
      }
    }

    function parseTimestampSeconds(ts) {
      const parts = String(ts || "").split(":").map(Number);
      if (parts.length === 2) return parts[0] * 60 + parts[1];
      if (parts.length === 3) return parts[0] * 3600 + parts[1] * 60 + parts[2];
      return 0;
    }

    function formatMMSS(sec) {
      const s = Math.max(0, Math.floor(sec || 0));
      const m = Math.floor(s / 60);
      const r = s % 60;
      return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
    }

    function computeEpisodeTimeline(ep) {
      const blocks = ep?.blocks || [];
      const totalDur = parseTimestampSeconds(ep?.duration) || 900;
      const ranges = blocks.map(() => ({ startSec: null, endSec: null, sentTimes: [] }));

      const hasAsrTimes = blocks.some(b => b.type !== "timestamp" && b.start_sec != null);

      if (hasAsrTimes) {
        // ASR episodes (e.g. Easy German): every block carries exact start_sec
        for (let i = 0; i < blocks.length; i++) {
          const b = blocks[i];
          if (b.type === "timestamp" || b.type === "footnote") continue;
          const st = b.start_sec != null ? Number(b.start_sec) : null;
          if (st == null) continue;
          let en = totalDur;
          for (let j = i + 1; j < blocks.length; j++) {
            const nb = blocks[j];
            if (nb.type === "question" || nb.type === "timestamp" || nb.type === "footnote") continue;
            if (nb.start_sec != null && Number(nb.start_sec) > st) {
              en = Number(nb.start_sec);
              break;
            }
          }
          if (en <= st) en = Math.min(totalDur, st + 15);
          ranges[i].startSec = st;
          ranges[i].endSec = en;
        }
      } else {
        // Script-anchored episodes (e.g. Goethe): interpolate by cumulative German char weight between [Zeit: MM:SS] anchors
        const anchors = [{ idx: -1, sec: 0 }];
        blocks.forEach((b, idx) => {
          if (b.type === "timestamp" && b.time) {
            const s = parseTimestampSeconds(b.time);
            if (s > anchors[anchors.length - 1].sec) {
              anchors.push({ idx, sec: s });
            }
          }
        });
        anchors.push({ idx: blocks.length, sec: Math.max(totalDur, anchors[anchors.length - 1].sec + 30) });

        for (let a = 0; a < anchors.length - 1; a++) {
          const startIdx = anchors[a].idx + 1;
          const endIdx = anchors[a + 1].idx;
          const t0 = anchors[a].sec;
          const t1 = anchors[a + 1].sec;
          const spokenIndices = [];
          const weights = [];
          for (let k = startIdx; k < endIdx; k++) {
            const b = blocks[k];
            if (!b || b.type === "timestamp" || b.type === "footnote") continue;
            const w = b.type === "jingle" ? 80 : Math.max(20, (b.de || "").length);
            spokenIndices.push(k);
            weights.push(w);
          }
          const sumW = weights.reduce((acc, v) => acc + v, 0) || 1;
          let cum = 0;
          spokenIndices.forEach((blkIdx, pos) => {
            const w = weights[pos];
            const bStart = t0 + (t1 - t0) * (cum / sumW);
            cum += w;
            const bEnd = t0 + (t1 - t0) * (cum / sumW);
            ranges[blkIdx].startSec = Number(bStart.toFixed(1));
            ranges[blkIdx].endSec = Number(bEnd.toFixed(1));
          });
        }
      }

      // Compute exact sentence-start timestamps (splitting at each sentence boundary . ! ?)
      blocks.forEach((b, i) => {
        const r = ranges[i];
        if (r.startSec == null || b.type === "timestamp" || b.type === "footnote") return;
        const sents = splitSentences(b.de || "", "de");
        if (!sents.length) return;
        const totalChars = sents.reduce((acc, s) => acc + Math.max(1, s.length), 0) || 1;
        const span = Math.max(0.5, (r.endSec ?? r.startSec) - r.startSec);
        let offset = 0;
        r.sentTimes = sents.map((s, sIdx) => {
          const rawSec = r.startSec + span * (offset / totalChars);
          offset += Math.max(1, s.length);
          // Slight 0.3s lead-in for non-first sentences so the first syllable is never clipped
          const sec = sIdx === 0 ? r.startSec : Math.max(r.startSec, rawSec - 0.3);
          return Number(sec.toFixed(1));
        });
      });

      return ranges;
    }

    function getSentenceAudioTime(blockIdx, lang, sentIdx) {
      const info = currentEpTimeline[blockIdx];
      if (!info || info.startSec == null) return null;
      const times = info.sentTimes || [];
      if (!times.length) return info.startSec;
      if (lang === "de") {
        return times[Math.min(times.length - 1, Math.max(0, sentIdx))];
      }
      // Map clicked ZH/EN sentence back to corresponding DE sentence start
      const ep = getActiveEpisode();
      const blk = ep?.blocks?.[blockIdx];
      const srcLen = splitSentences(blk?.[lang] || "", lang).length || 1;
      const [deStart] = mapSentenceRange(sentIdx, sentIdx, srcLen, times.length);
      return times[Math.min(times.length - 1, Math.max(0, deStart))];
    }

    function saveCurrentAudioProgress(force = false) {
      const audio = document.getElementById("ep-audio");
      const epId = audioSession.epId;
      if (!audio || !epId) return;
      // Never overwrite saved progress with 0 before pending resume has been applied
      if (!audioSession.resumeApplied && audio.currentTime < 0.5) return;
      const dur = Number.isFinite(audio.duration) && audio.duration > 0
        ? audio.duration
        : (parseTimestampSeconds(getActiveEpisode()?.duration) || 0);
      const t = audio.currentTime || 0;
      if (dur > 10 && t >= dur - 3) {
        setEpProgress(epId, { time: 0, duration: Math.round(dur), completed: true });
      } else if (t >= 1 || force) {
        setEpProgress(epId, {
          time: Number(t.toFixed(1)),
          duration: Math.round(dur),
          completed: false
        });
      }
    }

    function jumpAudio(seconds, autoPlay = true) {
      const audio = document.getElementById("ep-audio");
      if (!audio) return;
      const target = Math.max(0, Number(seconds) || 0);
      audioSession.pendingSec = target;
      const applyAndPlay = () => {
        try {
          audio.currentTime = target;
          audioSession.resumeApplied = true;
        } catch {}
        saveCurrentAudioProgress(true);
        if (autoPlay) audio.play().catch(() => {});
      };
      if (audio.readyState >= 1) {
        applyAndPlay();
      } else {
        audio.addEventListener("loadedmetadata", applyAndPlay, { once: true });
        audio.load();
        if (autoPlay) audio.play().catch(() => {});
      }
    }

    let currentVocabAudio = null;
    let currentVocabBtn = null;

    function stopVocabAudio() {
      if (currentVocabAudio) {
        currentVocabAudio.pause();
        currentVocabAudio = null;
      }
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
      if (currentVocabBtn) {
        currentVocabBtn.classList.remove("playing");
        currentVocabBtn = null;
      }
    }

    function speakGerman(text, btn) {
      if (!text || !window.speechSynthesis) return;
      const u = new SpeechSynthesisUtterance(text);
      u.lang = "de-DE";
      u.rate = 0.92;
      const voices = window.speechSynthesis.getVoices();
      const deVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith("de-de"))
        || voices.find(v => v.lang && v.lang.toLowerCase().startsWith("de"));
      if (deVoice) u.voice = deVoice;
      if (btn) {
        btn.classList.add("playing");
        currentVocabBtn = btn;
      }
      u.onend = u.onerror = () => {
        if (btn) btn.classList.remove("playing");
        if (currentVocabBtn === btn) currentVocabBtn = null;
      };
      window.speechSynthesis.speak(u);
    }

    function playVocabAudio(btn, url, fallbackText) {
      const wasSame = currentVocabBtn === btn;
      stopVocabAudio();
      if (wasSame) return;

      const mainAudio = document.getElementById("ep-audio");
      if (mainAudio && !mainAudio.paused) mainAudio.pause();

      if (!url) {
        speakGerman(fallbackText, btn);
        return;
      }
      const a = new Audio(url);
      currentVocabAudio = a;
      currentVocabBtn = btn;
      btn.classList.add("playing");
      const cleanup = () => {
        btn.classList.remove("playing");
        if (currentVocabAudio === a) currentVocabAudio = null;
        if (currentVocabBtn === btn) currentVocabBtn = null;
      };
      a.addEventListener("ended", cleanup);
      a.addEventListener("error", () => {
        cleanup();
        speakGerman(fallbackText, btn);
      });
      a.play().catch(() => {
        cleanup();
        speakGerman(fallbackText, btn);
      });
    }

    function renderSidebar() {
      const ch = getActiveChannel();
      const progressMap = loadAllProgress();
      const switcherEl = document.getElementById("channel-switcher");
      switcherEl.innerHTML = "";
      CHANNELS.forEach(c => {
        const b = document.createElement("button");
        b.className = "channel-btn" + (c.id === ch.id ? " active" : "");
        b.innerHTML = `${escapeHtml(c.short_name || c.title)}<span class="ch-cnt">${(c.episodes || []).length} 期</span>`;
        b.addEventListener("click", () => {
          if (state.channelId === c.id) return;
          saveCurrentAudioProgress();
          stopVocabAudio();
          state.channelId = c.id;
          const prevEpId = loadLastEpMap()[c.id];
          const targetEp = (c.episodes || []).find(e => e.id === prevEpId) || c.episodes?.[0];
          state.episodeId = targetEp?.id || null;
          state.showAnswers = false;
          localStorage.setItem("goethe-pod-channel", c.id);
          if (state.episodeId) saveLastEp(c.id, state.episodeId);
          const targetProg = getEpProgress(state.episodeId);
          pendingAutoPlayOnRender = Boolean(targetProg && !targetProg.completed && targetProg.time >= 1);
          document.getElementById("match-toast").classList.remove("visible");
          renderSidebar();
          renderContent();
          window.scrollTo({ top: 0, behavior: "smooth" });
        });
        switcherEl.appendChild(b);
      });

      document.getElementById("brand-badge").textContent = ch.badge || "Podcast";
      document.getElementById("podcast-title").textContent = ch.title;
      document.getElementById("podcast-sub").textContent =
        `${ch.subtitle_zh || ""} · ${ch.subtitle_de || ""}`;
      document.getElementById("ep-count").textContent = (ch.episodes || []).length;
      document.getElementById("last-updated").textContent = ch.last_updated || DATA.podcast.last_updated;
      document.getElementById("source-link").href = ch.source_url || "#";

      const listEl = document.getElementById("episode-list");
      listEl.innerHTML = "";
      const prefix = ch.episode_prefix || "Folge ";
      (ch.episodes || []).forEach(ep => {
        const prog = progressMap[ep.id];
        let progHtml = "";
        if (prog?.completed) {
          progHtml = `<div class="ep-progress-row done"><span>✓ 已听完</span></div>`;
        } else if (prog && prog.time >= 1) {
          const total = prog.duration || parseTimestampSeconds(ep.duration) || 1;
          const pct = Math.min(100, Math.max(2, Math.round((prog.time / total) * 100)));
          progHtml = `
            <div class="ep-progress-row">
              <span>⏸ ${formatMMSS(prog.time)}</span>
              <div class="ep-progress-track"><div class="ep-progress-fill" style="width:${pct}%"></div></div>
              <span>${pct}%</span>
            </div>`;
        }

        const btn = document.createElement("button");
        btn.className = "episode-item" + (ep.id === state.episodeId ? " active" : "");
        btn.innerHTML = `
          <div class="ep-num">
            <span>${escapeHtml(prefix)}${ep.number}</span>
            <span>${escapeHtml(ep.pub_date || ep.duration || "")}</span>
          </div>
          <div class="ep-title">${escapeHtml(ep.title_zh)}</div>
          <div class="ep-sub">${escapeHtml(ep.title_de)}</div>
          ${progHtml}
        `;
        btn.addEventListener("click", () => {
          if (state.episodeId === ep.id) return;
          saveCurrentAudioProgress();
          stopVocabAudio();
          state.episodeId = ep.id;
          state.showAnswers = false;
          saveLastEp(state.channelId, ep.id);
          const targetProg = getEpProgress(ep.id);
          pendingAutoPlayOnRender = Boolean(targetProg && !targetProg.completed && targetProg.time >= 1);
          document.getElementById("match-toast").classList.remove("visible");
          renderSidebar();
          renderContent();
          window.scrollTo({ top: 0, behavior: "smooth" });
        });
        listEl.appendChild(btn);
      });
    }

    function posBadgeClass(v) {
      const pos = (v.pos || "").toLowerCase();
      const art = (v.article || "").toLowerCase();
      if (art === "der" || pos.includes("(m")) return "pos-m";
      if (art === "die" || pos.includes("(f")) return "pos-f";
      if (art === "das" || pos.includes("(n")) return "pos-n";
      if (pos.includes("verb") || pos.includes("redewendung")) return "pos-v";
      return "";
    }

    function renderSentenceHtml(text, lang, blockIdx, query) {
      const sents = splitSentences(text, lang);
      return sents.map((s, idx) => {
        const sec = getSentenceAudioTime(blockIdx, lang, idx);
        const titleAttr = sec != null
          ? ` title="点击跳转音频至 ${formatMMSS(sec)} 并高亮对应译文"`
          : "";
        return `<span class="sent" data-block-idx="${blockIdx}" data-lang="${lang}" data-sent-idx="${idx}"${titleAttr}>${highlight(s, query)}</span>`;
      }).join(lang === "zh" ? "" : " ");
    }

    function renderContent() {
      // Preserve live playback progress if re-rendering the same episode (e.g. layout/lang/search change)
      const prevAudio = document.getElementById("ep-audio");
      const wasSameEp = prevAudio && audioSession.epId === state.episodeId;
      const wasPlayingSameEp = wasSameEp && !prevAudio.paused;
      if (wasSameEp) saveCurrentAudioProgress();

      const root = document.getElementById("content-root");
      const ep = getActiveEpisode();
      if (!ep) {
        root.innerHTML = '<div class="empty-state">暂无剧集数据。</div>';
        return;
      }
      saveLastEp(state.channelId, ep.id);
      currentEpTimeline = computeEpisodeTimeline(ep);
      const savedProg = getEpProgress(ep.id);
      const resumeSec = (savedProg && !savedProg.completed && savedProg.time >= 1) ? savedProg.time : 0;

      const activeLangs = ["de", "zh", "en"].filter(l => state.langs[l]);
      const colTemplate = `repeat(${Math.max(activeLangs.length, 1)}, minmax(0, 1fr))`;
      const q = state.search.trim().toLowerCase();
      const rawQ = state.search.trim();

      root.className = "content"
        + (state.layout === "stacked" ? " layout-stacked" : "")
        + (!state.showLines ? " hide-lines" : "")
        + (state.showAnswers ? " show-answers" : "");

      const langNames = { de: "DE · Deutsch", zh: "ZH · 中文", en: "EN · English" };
      const vocabList = ep.vocabulary || [];
      const exSections = ep.exercises?.sections || [];

      let html = `
        <section class="ep-header">
          <div class="ep-titles">
            <h2>${escapeHtml(ep.title_de)} · ${escapeHtml(ep.title_zh)}</h2>
            <div class="ep-titles-sub">${escapeHtml(ep.title_en)}</div>
          </div>
          <div class="ep-meta">
            <span class="meta-pill">🎙 主持：${escapeHtml(ep.host || "Linda Achtermann")}</span>
            ${ep.guest ? `<span class="meta-pill">👤 嘉宾：${escapeHtml(ep.guest)}</span>` : ""}
            ${ep.duration ? `<span class="meta-pill">⏱ 时长：${escapeHtml(ep.duration)}</span>` : ""}
            ${ep.pub_date ? `<span class="meta-pill">📅 发布：${escapeHtml(ep.pub_date)}</span>` : ""}
            ${ep.source_pdf ? `<span class="meta-pill">📄 ${escapeHtml(ep.source_pdf)}</span>` : ""}
          </div>
          ${ep.summary_zh ? `<div class="ep-summary"><strong>内容提要：</strong>${escapeHtml(ep.summary_zh)}</div>` : ""}
        </section>
      `;

      // Sticky Audio Player
      if (ep.audio_url) {
        html += `
          <div class="audio-card">
            <span class="audio-label">🎧 边听边看</span>
            <audio id="ep-audio" controls preload="metadata" src="${escapeHtml(ep.audio_url)}"></audio>
            <div class="audio-controls">
              ${resumeSec >= 1 ? `<button class="resume-pill" id="btn-resume-saved" title="从上次未听完的位置继续播放">▶ 继续 ${formatMMSS(resumeSec)}</button><button class="mini-btn" id="btn-restart-audio" title="清除进度并从 00:00 开始播放">↺ 重头</button>` : ""}
              <button class="mini-btn" id="btn-back-10" title="后退10秒">⏪ 10s</button>
              <button class="mini-btn" id="btn-fwd-10" title="前进10秒">10s ⏩</button>
              <button class="mini-btn ${state.clickToSeek ? "active" : ""}" id="btn-click-seek" title="点击任意德语/译文句子，自动跳转到该句对应的音频位置">🎯 点句跳转</button>
              ${[0.75, 0.9, 1.0, 1.25].map(r =>
                `<button class="mini-btn speed-btn ${state.playbackRate === r ? "active" : ""}" data-rate="${r}">${r}x</button>`
              ).join("")}
              <a class="mini-btn" href="${escapeHtml(ep.audio_url)}" target="_blank" rel="noopener">MP3 直链 ↗</a>
              ${ep.episode_link ? `<a class="mini-btn" href="${escapeHtml(ep.episode_link)}" target="_blank" rel="noopener">播客页 ↗</a>` : ""}
            </div>
          </div>
        `;
      }

      // Section Jump Nav
      html += `
        <div class="section-nav">
          <div class="nav-pills">
            <a class="nav-pill active" href="#sec-transcript">📄 三语逐字稿</a>
            <a class="nav-pill" href="#sec-vocab">📖 本期词汇表 (${vocabList.length})</a>
            <a class="nav-pill" href="#sec-exercises">✏️ 配套练习与答案 (${exSections.length})</a>
          </div>
          <div class="align-tip">💡 提示：点击原文任意句子可自动按句首跳转音频并高亮对应译文；拖选文字仅定位译文；未听完的进度会自动记忆</div>
        </div>
      `;

      // Transcript section
      html += `<section id="sec-transcript">`;
      if (activeLangs.length > 0) {
        html += `<div class="col-headers" style="grid-template-columns:${colTemplate};">
          ${activeLangs.map(l => `<div>${langNames[l]}</div>`).join("")}
        </div>`;
      }

      const indexedBlocks = (ep.blocks || []).map((b, i) => ({ b, i })).filter(({ b }) => {
        if (!q) return true;
        if (b.type === "timestamp") return false;
        return ["de", "zh", "en", "speaker", "term"].some(k =>
          (b[k] || "").toLowerCase().includes(q)
        );
      });

      if (indexedBlocks.length === 0) {
        html += `<div class="empty-state">逐字稿中未找到包含 “${escapeHtml(rawQ)}” 的段落。</div>`;
      } else {
        html += `<div class="blocks">`;
        indexedBlocks.forEach(({ b, i }) => {
          if (b.type === "timestamp") {
            const secs = parseTimestampSeconds(b.time);
            html += `<div class="timestamp-divider">
              <button class="ts-jump" data-jump-sec="${secs}" title="点击跳转音频至 ${escapeHtml(b.time)}">⏱ Zeit ${escapeHtml(b.time)} ▶</button>
            </div>`;
            return;
          }

          const cardClass = [
            "block-card",
            b.type === "question" ? "block-question" : "",
            b.type === "vocab" ? "block-vocab" : "",
            b.type === "jingle" ? "block-jingle" : "",
            b.type === "footnote" ? "block-footnote" : ""
          ].filter(Boolean).join(" ");

          let badge = "";
          if (b.type === "host") {
            badge = `<span class="speaker-tag speaker-host">🎙 ${escapeHtml(b.speaker || "Linda Achtermann")}</span>`;
          } else if (b.type === "guest") {
            badge = `<span class="speaker-tag speaker-guest">💬 ${escapeHtml(b.speaker || "Gast")}</span>`;
          } else if (b.type === "vocab") {
            badge = `<span class="speaker-tag speaker-vocab">📖 Worterklärung · ${escapeHtml(b.term || "")}</span>`;
          } else if (b.type === "question") {
            badge = `<span class="speaker-tag" style="background:rgba(255,255,255,0.16);color:#fff;">❓ 核心访谈问题</span>`;
          }

          const rightMeta = b.start_sec != null
            ? `<button class="block-ts-btn ts-jump" data-jump-sec="${escapeHtml(b.start_sec)}" title="点击从 ${escapeHtml(b.time || "")} 开始播放">▶ ${escapeHtml(b.time || "")}</button>`
            : (b.lines ? `<div class="line-ref">L${escapeHtml(b.lines || "")}</div>` : "");

          const metaRow = (badge || rightMeta)
            ? `<div class="block-meta"><div>${badge}</div><div>${rightMeta}</div></div>`
            : "";

          const cells = activeLangs.map(l => `
            <div class="lang-cell lang-${l}" data-lang="${l}">
              <div class="lang-label">${langNames[l]}</div>
              <div>${renderSentenceHtml(b[l] || "", l, i, rawQ)}</div>
            </div>
          `).join("");

          html += `
            <article class="${cardClass}" data-block-idx="${i}">
              ${metaRow}
              <div class="tri-grid" style="grid-template-columns:${colTemplate};">
                ${cells}
              </div>
            </article>
          `;
        });
        html += `</div>`;
      }
      html += `</section>`;

      // Vocabulary section
      const filteredVocab = vocabList.filter(v => {
        if (!q) return true;
        return ["word", "meaning_de", "meaning_zh", "meaning_en", "example_de", "example_zh"].some(k =>
          (v[k] || "").toLowerCase().includes(q)
        );
      });

      html += `
        <section id="sec-vocab" class="section-card">
          <div class="section-header">
            <h3>📖 本期核心词汇表（Vokabelliste · ${filteredVocab.length} 词）</h3>
            <span class="meta-pill">${ep.vocab_source === "official" ? "来源：歌德学院官方 Vokabelliste + 中英释义与例句" : "来源：本期核心 B2/C1 精选词汇"}</span>
          </div>
          <div class="vocab-grid">
            ${filteredVocab.map((v, idx) => {
              const nounMeta = v.article ? `${v.article} ` : "";
              const pluralStr = v.plural ? ` (${v.plural})` : "";
              const displayWord = v.word && v.article && !v.word.toLowerCase().startsWith(v.article.toLowerCase() + " ")
                ? `${nounMeta}${v.word}${pluralStr}`
                : `${v.word || ""}${pluralStr}`;
              const cleanSpeakWord = `${v.article && !String(v.word || "").toLowerCase().startsWith(String(v.article).toLowerCase() + " ") ? v.article.replace(/\\([^)]*\\)/g, "").trim() + " " : ""}${String(v.word || "").replace(/;.*$/, "").replace(/\\([^)]*\\)/g, "").trim()}`;
              const isDwds = v.audio_source === "dwds";
              return `
                <div class="vocab-item">
                  <div class="vocab-top">
                    <span class="vocab-word">${idx + 1}. ${highlight(displayWord, rawQ)}</span>
                    ${v.pos ? `<span class="pos-badge ${posBadgeClass(v)}">${escapeHtml(v.pos)}</span>` : ""}
                  </div>
                  <div class="vocab-pron">
                    ${v.ipa ? `<span class="vocab-ipa" title="国际音标 IPA">[${escapeHtml(v.ipa)}]</span>` : ""}
                    <button class="pron-btn vocab-play-btn"
                      data-audio-url="${escapeHtml(v.audio_url || "")}"
                      data-speak-text="${escapeHtml(cleanSpeakWord)}"
                      title="${isDwds ? "DWDS 德国国家词典真人发音（离线时自动切换德语朗读）" : "德语标准发音"}">
                      🔊 ${isDwds ? "词典真人" : "标准发音"}
                    </button>
                    ${v.context_sec != null ? `
                      <button class="pron-btn ctx-btn vocab-ctx-btn"
                        data-jump-sec="${escapeHtml(v.context_sec)}"
                        title="跳转至播客原音频中出现该词的语境位置">
                        🎙 听原文 (${escapeHtml(v.context_time || "")})
                      </button>
                    ` : ""}
                  </div>
                  <div class="vocab-meaning-zh">${highlight(v.meaning_zh || "", rawQ)}</div>
                  ${v.meaning_en ? `<div class="vocab-meaning-en">${highlight(v.meaning_en, rawQ)}</div>` : ""}
                  ${v.meaning_de ? `<div class="vocab-meaning-de">DE: ${highlight(v.meaning_de, rawQ)}</div>` : ""}
                  ${v.quote_de ? `<div class="vocab-quote">🎙 原文：${highlight(v.quote_de, rawQ)}</div>` : ""}
                  ${v.example_de ? `
                    <div class="vocab-example">
                      <div class="ex-de">✍️ 例句：${highlight(v.example_de, rawQ)}
                        <button class="ex-speak-btn" data-speak-text="${escapeHtml(v.example_de)}" title="朗读德语例句">🔊</button>
                      </div>
                      ${v.example_zh ? `<div class="ex-tr">${highlight(v.example_zh, rawQ)}</div>` : ""}
                      ${v.example_en ? `<div class="ex-tr">${highlight(v.example_en, rawQ)}</div>` : ""}
                    </div>
                  ` : ""}
                </div>
              `;
            }).join("")}
          </div>
        </section>
      `;

      // Exercises section
      html += `
        <section id="sec-exercises" class="section-card">
          <div class="section-header">
            <h3>✏️ 配套练习与参考答案（Arbeits- und Lösungsblatt）</h3>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
              <span class="meta-pill">${escapeHtml(ep.exercises?.source_note || "配套 B2/C1 综合练习")}</span>
              <button class="nav-pill ${state.showAnswers ? "active" : ""}" id="btn-toggle-answers">
                ${state.showAnswers ? "🙈 隐藏参考答案" : "👁 显示参考答案与解析"}
              </button>
            </div>
          </div>
          ${exSections.map((sec, sIdx) => {
            let body = "";
            if (sec.word_bank && sec.word_bank.length) {
              body += `<div class="word-bank"><strong>词库：</strong>${sec.word_bank.map(w => `<span class="wb-chip">${escapeHtml(w)}</span>`).join("")}</div>`;
            }
            if (sec.type === "matching") {
              body += `
                <table class="match-table">
                  <thead>
                    <tr>
                      <th style="width:28%;">德语术语 / 表达</th>
                      <th>德语释义（对应匹配）</th>
                      <th style="width:24%;">中文释义</th>
                    </tr>
                  </thead>
                  <tbody>
                    ${(sec.items || []).map(it => `
                      <tr>
                        <td><strong>${escapeHtml(it.number)}. ${escapeHtml(it.term || it.prompt_de || "")}</strong></td>
                        <td>${escapeHtml(it.match || it.text_de || "")}</td>
                        <td><span class="ex-answer" style="margin:0;padding:4px 8px;">${escapeHtml(it.meaning_zh || it.answer || "")}</span></td>
                      </tr>
                    `).join("")}
                  </tbody>
                </table>
              `;
            } else if (sec.type === "cloze") {
              body += (sec.items || []).map(it => {
                const sentenceHtml = escapeHtml(it.text_de || it.prompt_de || "")
                  .replace(/_{3,}/g, `<input class="cloze-input" type="text" placeholder="填入词汇…" />`);
                return `
                  <div class="ex-item">
                    <div><strong>${escapeHtml(it.number)}.</strong> ${sentenceHtml}</div>
                    <div class="ex-answer">
                      <strong>参考答案：</strong>${escapeHtml(it.answer || "")}
                      ${it.explanation_zh ? ` — ${escapeHtml(it.explanation_zh)}` : ""}
                    </div>
                  </div>
                `;
              }).join("");
            } else {
              // MCQ or open
              body += (sec.items || []).map((it, iIdx) => `
                <div class="ex-item">
                  <div class="ex-prompt">
                    ${escapeHtml(it.number)}. ${escapeHtml(it.prompt_de || it.text_de || "")}
                    ${it.prompt_zh ? `<span class="ex-prompt-zh">${escapeHtml(it.prompt_zh)}</span>` : ""}
                  </div>
                  ${it.options && it.options.length ? `
                    <div class="ex-options">
                      ${it.options.map((opt, oIdx) => `
                        <label class="ex-opt">
                          <input type="checkbox" name="ex-${sIdx}-${iIdx}" value="${oIdx}" />
                          <span>${escapeHtml(opt)}</span>
                        </label>
                      `).join("")}
                    </div>
                  ` : ""}
                  <div class="ex-answer">
                    <strong>参考答案：</strong>${escapeHtml(it.answer || "")}
                    ${it.explanation_zh ? `<div style="margin-top:3px;">${escapeHtml(it.explanation_zh)}</div>` : ""}
                  </div>
                </div>
              `).join("");
            }

            return `
              <div class="ex-section">
                <h4>${escapeHtml(sec.title_de || "")}${sec.title_zh ? ` <span class="ex-prompt-zh">${escapeHtml(sec.title_zh)}</span>` : ""}</h4>
                ${body}
              </div>
            `;
          }).join("")}
        </section>
      `;

      root.innerHTML = html;

      // Bind audio controls & persistent progress resume
      const audioEl = document.getElementById("ep-audio");
      const shouldAutoPlay = pendingAutoPlayOnRender || wasPlayingSameEp;
      pendingAutoPlayOnRender = false;

      if (audioEl) {
        audioSession = {
          epId: ep.id,
          resumeApplied: resumeSec < 1,
          pendingSec: resumeSec
        };
        audioEl.playbackRate = state.playbackRate;

        const applySavedResume = (triggerPlay = false) => {
          if (audioSession.epId !== ep.id) return;
          if (!audioSession.resumeApplied && audioSession.pendingSec >= 1) {
            const dur = Number.isFinite(audioEl.duration) ? audioEl.duration : Infinity;
            const target = Math.min(audioSession.pendingSec, Math.max(0, dur - 2));
            try {
              audioEl.currentTime = target;
              audioSession.resumeApplied = true;
            } catch {}
          }
          if (triggerPlay) {
            audioEl.play().catch(() => {});
          }
        };

        if (resumeSec >= 1) {
          if (audioEl.readyState >= 1) {
            applySavedResume(shouldAutoPlay);
          } else {
            audioEl.addEventListener("loadedmetadata", () => applySavedResume(shouldAutoPlay), { once: true });
            audioEl.addEventListener("canplay", () => applySavedResume(false), { once: true });
          }
          // Safety net: if user hits native Play before metadata applied resume
          audioEl.addEventListener("play", () => {
            if (!audioSession.resumeApplied && audioSession.pendingSec >= 1) {
              applySavedResume(false);
            }
          });
        } else if (shouldAutoPlay) {
          audioEl.play().catch(() => {});
        }

        let lastSaveTs = 0;
        audioEl.addEventListener("timeupdate", () => {
          const now = Date.now();
          if (now - lastSaveTs >= 1500) {
            lastSaveTs = now;
            saveCurrentAudioProgress();
          }
        });
        audioEl.addEventListener("pause", () => {
          saveCurrentAudioProgress();
          renderSidebar();
        });
        audioEl.addEventListener("seeked", () => {
          saveCurrentAudioProgress();
        });
        audioEl.addEventListener("ended", () => {
          const dur = Number.isFinite(audioEl.duration) ? Math.round(audioEl.duration) : parseTimestampSeconds(ep.duration);
          setEpProgress(ep.id, { time: 0, duration: dur, completed: true });
          renderSidebar();
        });

        document.getElementById("btn-resume-saved")?.addEventListener("click", () => {
          stopVocabAudio();
          jumpAudio(resumeSec, true);
        });
        document.getElementById("btn-restart-audio")?.addEventListener("click", () => {
          stopVocabAudio();
          setEpProgress(ep.id, { time: 0, duration: parseTimestampSeconds(ep.duration), completed: false });
          jumpAudio(0, true);
          renderSidebar();
        });
        document.getElementById("btn-click-seek")?.addEventListener("click", e => {
          state.clickToSeek = !state.clickToSeek;
          localStorage.setItem("de-podcast-click-seek", String(state.clickToSeek));
          e.currentTarget.classList.toggle("active", state.clickToSeek);
        });
        document.getElementById("btn-back-10")?.addEventListener("click", () => {
          audioEl.currentTime = Math.max(0, audioEl.currentTime - 10);
          saveCurrentAudioProgress(true);
        });
        document.getElementById("btn-fwd-10")?.addEventListener("click", () => {
          audioEl.currentTime = Math.min(audioEl.duration || audioEl.currentTime + 10, audioEl.currentTime + 10);
          saveCurrentAudioProgress(true);
        });
        document.querySelectorAll(".speed-btn").forEach(btn => {
          btn.addEventListener("click", () => {
            state.playbackRate = parseFloat(btn.dataset.rate);
            localStorage.setItem("de-podcast-rate", String(state.playbackRate));
            audioEl.playbackRate = state.playbackRate;
            document.querySelectorAll(".speed-btn").forEach(b => b.classList.toggle("active", b === btn));
          });
        });
      } else {
        audioSession = { epId: null, resumeApplied: true, pendingSec: 0 };
      }

      // Bind timestamp jumps & vocab context jumps
      document.querySelectorAll(".ts-jump, .vocab-ctx-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          stopVocabAudio();
          jumpAudio(parseFloat(btn.dataset.jumpSec || "0"), true);
        });
      });

      // Bind vocabulary pronunciation buttons
      document.querySelectorAll(".vocab-play-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          playVocabAudio(btn, btn.dataset.audioUrl, btn.dataset.speakText);
        });
      });

      // Bind example sentence TTS buttons
      document.querySelectorAll(".ex-speak-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          stopVocabAudio();
          speakGerman(btn.dataset.speakText || "", btn);
        });
      });

      // Bind answer toggle
      document.getElementById("btn-toggle-answers")?.addEventListener("click", () => {
        state.showAnswers = !state.showAnswers;
        root.classList.toggle("show-answers", state.showAnswers);
        const btn = document.getElementById("btn-toggle-answers");
        if (btn) {
          btn.classList.toggle("active", state.showAnswers);
          btn.textContent = state.showAnswers ? "🙈 隐藏参考答案" : "👁 显示参考答案与解析";
        }
      });

      // Bind sentence click alignment + sentence-start audio jump!
      document.querySelectorAll(".sent").forEach(el => {
        el.addEventListener("click", () => {
          const sel = window.getSelection();
          if (sel && sel.toString().trim().length > 0) return; // dragging selection only aligns text
          const bIdx = parseInt(el.dataset.blockIdx, 10);
          const sIdx = parseInt(el.dataset.sentIdx, 10);
          const lang = el.dataset.lang;
          let jumpedSec = null;
          if (state.clickToSeek) {
            const sec = getSentenceAudioTime(bIdx, lang, sIdx);
            if (sec != null) {
              jumpedSec = sec;
              stopVocabAudio();
              jumpAudio(sec, true);
            }
          }
          highlightAligned(bIdx, lang, sIdx, sIdx, true, jumpedSec);
        });
      });
    }

    // Selection-based automatic alignment & scroll-to-translation!
    function handleTextSelection() {
      const sel = window.getSelection();
      if (!sel || sel.isCollapsed || !sel.toString().trim()) return;
      const anchorEl = (sel.anchorNode?.nodeType === 1 ? sel.anchorNode : sel.anchorNode?.parentElement)?.closest?.(".sent");
      const focusEl = (sel.focusNode?.nodeType === 1 ? sel.focusNode : sel.focusNode?.parentElement)?.closest?.(".sent");
      const targetEl = anchorEl || focusEl;
      if (!targetEl) return;

      const bIdx = parseInt(targetEl.dataset.blockIdx, 10);
      const srcLang = targetEl.dataset.lang;
      let startIdx = parseInt(targetEl.dataset.sentIdx, 10);
      let endIdx = startIdx;

      if (anchorEl && focusEl && anchorEl.dataset.blockIdx === focusEl.dataset.blockIdx && anchorEl.dataset.lang === focusEl.dataset.lang) {
        const a = parseInt(anchorEl.dataset.sentIdx, 10);
        const f = parseInt(focusEl.dataset.sentIdx, 10);
        startIdx = Math.min(a, f);
        endIdx = Math.max(a, f);
      }
      highlightAligned(bIdx, srcLang, startIdx, endIdx, true);
    }

    document.addEventListener("mouseup", () => setTimeout(handleTextSelection, 10));
    document.addEventListener("keyup", e => {
      if (e.shiftKey) setTimeout(handleTextSelection, 10);
    });
    document.getElementById("match-toast-close").addEventListener("click", () => {
      document.getElementById("match-toast").classList.remove("visible");
      clearAlignmentHighlights();
    });

    // Global toolbar bindings
    document.getElementById("search-input").addEventListener("input", e => {
      state.search = e.target.value;
      renderContent();
    });

    document.querySelectorAll("[data-lang]").forEach(btn => {
      btn.addEventListener("click", () => {
        const l = btn.dataset.lang;
        const activeCount = Object.values(state.langs).filter(Boolean).length;
        if (state.langs[l] && activeCount === 1) return;
        state.langs[l] = !state.langs[l];
        btn.classList.toggle("active", state.langs[l]);
        renderContent();
      });
    });

    document.getElementById("btn-columns").addEventListener("click", () => {
      state.layout = "columns";
      document.getElementById("btn-columns").classList.add("active");
      document.getElementById("btn-stacked").classList.remove("active");
      renderContent();
    });

    document.getElementById("btn-stacked").addEventListener("click", () => {
      state.layout = "stacked";
      document.getElementById("btn-stacked").classList.add("active");
      document.getElementById("btn-columns").classList.remove("active");
      renderContent();
    });

    document.getElementById("btn-lines").addEventListener("click", e => {
      state.showLines = !state.showLines;
      e.currentTarget.classList.toggle("active", state.showLines);
      renderContent();
    });

    document.getElementById("btn-font-dec").addEventListener("click", () => {
      state.fontSize = Math.max(13, state.fontSize - 1);
      document.documentElement.style.setProperty("--font-size", state.fontSize + "px");
    });

    document.getElementById("btn-font-inc").addEventListener("click", () => {
      state.fontSize = Math.min(21, state.fontSize + 1);
      document.documentElement.style.setProperty("--font-size", state.fontSize + "px");
    });

    const themeBtn = document.getElementById("btn-theme");
    themeBtn.textContent = state.theme === "dark" ? "☀️" : "🌙";
    themeBtn.addEventListener("click", () => {
      state.theme = state.theme === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", state.theme);
      localStorage.setItem("goethe-pod-theme", state.theme);
      themeBtn.textContent = state.theme === "dark" ? "☀️" : "🌙";
    });

    window.addEventListener("beforeunload", () => saveCurrentAudioProgress());
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "hidden") saveCurrentAudioProgress();
    });

    renderSidebar();
    renderContent();
  </script>
</body>
</html>
"""


def merge_episodes():
    today = "2026-12-13"
    goethe_meta = {
        "id": "goethe",
        "badge": "Goethe-Institut",
        "short_name": "歌德 · kurz & bündig",
        "title": "kurz & bündig — Europanetzwerk Deutsch",
        "subtitle_de": "Staffel „Sie verändern Deutschland“ (B2/C1)",
        "subtitle_zh": "歌德学院 · 欧洲德语网络播客",
        "subtitle_en": "Goethe-Institut · Season \"They Are Changing Germany\"",
        "source_url": "https://www.goethe.de/en/spr/sbp/eur/pod.html",
        "rss_url": "https://goethe-institut.stationista.com/feeds/kurz-buendig",
        "episode_prefix": "Folge ",
        "last_updated": today,
    }
    eg_meta = {
        "id": "easygerman",
        "badge": "Easy German",
        "short_name": "Easy German",
        "title": "Easy German Podcast",
        "subtitle_de": "Deutsch lernen mit Muttersprachlern",
        "subtitle_zh": "地道德语母语者播客（2026年11月起）",
        "subtitle_en": "Learn German with native speakers",
        "source_url": "https://www.easygerman.fm/",
        "rss_url": "https://proxyfeed.svmaudio.com/feeds/easygerman/feed.xml",
        "episode_prefix": "#",
        "last_updated": today,
    }

    goethe_eps = []
    if DATA_DIR.exists():
        for fp in sorted(DATA_DIR.glob("ep_*.json")):
            goethe_eps.append(json.loads(fp.read_text(encoding="utf-8")))
        goethe_eps.sort(key=lambda e: e.get("number", 0))

    eg_eps = []
    eg_dir = DATA_DIR / "easygerman"
    if eg_dir.exists():
        for fp in sorted(eg_dir.glob("ep_*.json")):
            eg_eps.append(json.loads(fp.read_text(encoding="utf-8")))
        # Show newest Easy German episodes first
        eg_eps.sort(key=lambda e: e.get("number", 0), reverse=True)

    channels = [{**goethe_meta, "episodes": goethe_eps}]
    if eg_eps:
        channels.append({**eg_meta, "episodes": eg_eps})

    merged = {
        "podcast": goethe_meta,
        "episodes": goethe_eps,
        "channels": channels,
    }
    DATA_PATH.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    return merged


def main():
    data = merge_episodes()
    embedded_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__PODCAST_DATA__", embedded_json)
    OUT_PATH.write_text(html, encoding="utf-8")
    counts = ", ".join(f"{c['id']}:{len(c['episodes'])}" for c in data.get("channels", []))
    print(f"Built {OUT_PATH} ({counts}, {len(html):,} bytes)")


if __name__ == "__main__":
    main()
