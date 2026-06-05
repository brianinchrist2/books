#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate a multi-page HTML reading system from the MHT file of
《家教会的本体论革命》.

Run:  python generate_book.py
Output: ./book/  (22 HTML files)
"""

import os
import re
import quopri

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MHT_PATH = os.path.join(SCRIPT_DIR, "家教会的本体论革命.mht")
OUT_DIR = os.path.join(SCRIPT_DIR, "book2")

# ---------------------------------------------------------------------------
# Step 1: Read & decode the MHT file
# ---------------------------------------------------------------------------

def decode_mht(path: str) -> str:
    with open(path, "rb") as f:
        raw = f.read()

    # MHT boundary is on the first line after MIME-Version header
    # boundary="----=_NextPart_..."
    m = re.search(rb'boundary="([^"]+)"', raw[:500])
    if not m:
        raise ValueError("Cannot find MIME boundary in MHT file")
    boundary = b"--" + m.group(1)

    parts = raw.split(boundary)
    # Part index 1 is the HTML part (part index 0 is preamble)
    html_part = parts[1]

    # Separate MIME headers from body
    header_end = html_part.find(b"\r\n\r\n")
    body_qp = html_part[header_end + 4:]

    # QP decode
    decoded_bytes = quopri.decodestring(body_qp)

    # Decode as UTF-8 (the file uses ASCII + numeric HTML entities for CJK)
    html_str = decoded_bytes.decode("utf-8", errors="replace")

    # Unescape numeric HTML entities  &#NNNNN; -> unicode char
    def _entity_replace(m):
        return chr(int(m.group(1)))

    html_str = re.sub(r"&#(\d+);", _entity_replace, html_str)

    return html_str


# ---------------------------------------------------------------------------
# Step 2: Clean Word HTML fragment
# ---------------------------------------------------------------------------

def clean_word_html(fragment: str) -> str:
    """Remove Word-specific cruft from an HTML fragment."""

    # Remove <!--[if ...]>...<![endif]--> HTML conditional comment blocks
    fragment = re.sub(
        r"<!--\[if[^\]]*\]>.*?<!\[endif\]-->",
        "",
        fragment,
        flags=re.DOTALL,
    )

    # Remove <![if ...]>...<![endif]> non-HTML conditional blocks (footnote markers etc.)
    fragment = re.sub(
        r"<!\[if[^\]]*\]>.*?<!\[endif\]>",
        "",
        fragment,
        flags=re.DOTALL,
    )

    # Remove <xml>...</xml> blocks
    fragment = re.sub(r"<xml>.*?</xml>", "", fragment, flags=re.DOTALL)

    # Remove <w:...>...</w:...> Word XML tags
    fragment = re.sub(r"<w:[^>]*/?>.*?</w:[^>]+>", "", fragment, flags=re.DOTALL)
    fragment = re.sub(r"<w:[^>]*/?>", "", fragment)

    # Remove <o:p> empty paragraph tags (with optional &nbsp; content)
    fragment = re.sub(r"<o:p>\s*(&nbsp;)?\s*</o:p>", "", fragment)

    # Remove VML / shape markup  <v:...>...</v:...>
    fragment = re.sub(r"<v:[^>]*/?>.*?</v:[^>]+>", "", fragment, flags=re.DOTALL)
    fragment = re.sub(r"<v:[^>]*/?>", "", fragment)

    # Unwrap <span class=SpellE> and <span class=GramE> (keep inner content)
    fragment = re.sub(r'<span\s+class=(?:SpellE|GramE)>(.*?)</span>', r'\1', fragment, flags=re.DOTALL)

    # Remove mso-bookmark spans (keep content)
    fragment = re.sub(r"<span\s+style='mso-bookmark:[^']*'>(.*?)</span>", r"\1", fragment, flags=re.DOTALL)

    # Strip mso-* properties from style attributes (simplify inline styles)
    def _clean_style(style_val: str) -> str:
        # Remove mso-* declarations
        style_val = re.sub(r"mso-[^;:]+:[^;]+;?", "", style_val)
        # Remove font-family references (we use CSS variables for fonts)
        style_val = re.sub(r"font-family:[^;]+;?", "", style_val)
        # Remove color declarations (we apply our own palette)
        style_val = re.sub(r"color:[^;]+;?", "", style_val)
        # Remove background-color from inline styles
        style_val = re.sub(r"background(?:-color)?:[^;]+;?", "", style_val)
        # Remove language declarations
        style_val = re.sub(r"language:[^;]+;?", "", style_val)
        # Clean up separators and whitespace
        style_val = re.sub(r"\s+", " ", style_val).strip("; \t\n")
        return style_val

    def _strip_single_quote_styles(m):
        cleaned = _clean_style(m.group(1))
        if cleaned:
            return f" style='{cleaned}'"
        return ""

    def _strip_double_quote_styles(m):
        cleaned = _clean_style(m.group(1))
        if cleaned:
            return f' style="{cleaned}"'
        return ""

    fragment = re.sub(r"\s+style='([^']*)'", _strip_single_quote_styles, fragment)
    fragment = re.sub(r'\s+style="([^"]*)"', _strip_double_quote_styles, fragment)

    # Remove lang= attributes
    fragment = re.sub(r'\s+lang=["\']?[\w-]+["\']?', "", fragment)

    # Remove align= attributes on headings (we use CSS)
    fragment = re.sub(r'\s+align=\w+', "", fragment)

    # Remove empty <span> tags that have no attributes and no content
    fragment = re.sub(r'<span>\s*</span>', "", fragment)

    # Remove orphan closing tags at the start (artifacts from slicing mid-element)
    # e.g., </div> </section> that appear after the opening heading but before first real content
    fragment = re.sub(r'^[\s\n]*(</[^>]+>[\s\n]*)+', "", fragment)

    # Remove stray </div> and </section> closing tags scattered after headings
    # (artifacts of the Word HTML div structure being broken by our slice)
    fragment = re.sub(r'(</h[1-6]>)\s*\n\s*</div>', r'\1', fragment)
    fragment = re.sub(r'(</(?:h[1-6]|p|blockquote)>)\s*\n\s*</div>\s*\n', r'\1\n', fragment)

    # Remove orphan closing div/section tags not preceded by opening counterparts in fragment
    # Count opens vs closes in fragment to detect orphans
    open_divs = len(re.findall(r'<div\b', fragment))
    close_divs = len(re.findall(r'</div>', fragment))
    # Remove excess closing divs (more closes than opens) from start of fragment
    excess_closes = close_divs - open_divs
    if excess_closes > 0:
        for _ in range(excess_closes):
            fragment = re.sub(r'\s*</div>\s*', "", fragment, count=1)

    # Collapse runs of blank lines
    fragment = re.sub(r"\n{3,}", "\n\n", fragment)

    return fragment


# ---------------------------------------------------------------------------
# Step 3: Section definitions
# ---------------------------------------------------------------------------

# Each entry: (output_filename, display_title, part_label, chapter_label,
#              [anchor_ids to collect into this file])
# Anchors listed = all top-level section/subsection anchors to include.
# Slicing: content from first anchor through to (but not including) the first
# anchor of the NEXT section entry.

SECTIONS = [
    # (filename,        title,                              part_label,  chap_label, start_anchors)
    ("preface",       "前言：教会论本体的回归",              "",          "",         "_Toc229063584"),
    ("keywords",      "关键术语简释",                        "",          "",         "_Toc229063591"),
    ("introduction",  '导言：从“形式的困境”到“国度的呼唤”',   "",          "",         "_Toc229063592"),
    # Part 1 header + Chapter 1 merged
    ("part1",         "第一章 身份的迷失",                   "第一部 解构与危机", "第一章", "_Toc229063598"),
    # Part 2 header merged into chapter02
    ("chapter02",     "第二章 寻找蓝图",                     "第二部 本体与根基", "第二章", "_Toc229063606"),
    ("chapter03",     "第三章 上帝的计划与使命",             "第二部 本体与根基", "第三章", "_Toc229063614"),
    ("chapter04",     "第四章 神圣的原型：Oikos",            "第二部 本体与根基", "第四章", "_Toc229063620"),
    ("chapter05",     "第五章 国度社群：Koinonia",           "第二部 本体与根基", "第五章", "_Toc229063627"),
    # Part 3 merged into chapter06
    ("chapter06",     "第六章 救赎史的轨迹",                 "第三部 国度的动态扩张", "第六章", "_Toc229063633"),
    ("chapter07",     "第七章 动态的策略",                   "第三部 国度的动态扩张", "第七章", "_Toc229063642"),
    # Part 4 merged into chapter08
    ("chapter08",     "第八章 Oikonomia（上）",              "第四部 治理与秩序：Oikonomia", "第八章", "_Toc229063651"),
    ("chapter09",     "第九章 Oikonomia（下）",              "第四部 治理与秩序：Oikonomia", "第九章", "_Toc229063660"),
    ("chapter10",     "第十章 国度的权能",                   "第四部 治理与秩序：Oikonomia", "第十章", "_Toc229063667"),
    # Part 5 merged into chapter11
    ("chapter11",     "第十一章 祭坛的转移",                 "第五部 实践与生活", "第十一章", "_Toc229063673"),
    ("chapter12",     "第十二章 神圣爱宴",                   "第五部 实践与生活", "第十二章", "_Toc229063682"),
    ("chapter13",     "第十三章 互动式聚会",                 "第五部 实践与生活", "第十三章", "_Toc229063691"),
    ("chapter14",     "第十四章 从孤立到联结",               "第五部 实践与生活", "第十四章", "_Toc229063699"),
    ("chapter15",     "第十五章 功能的分化与协作",           "第五部 实践与生活", "第十五章", "_Toc229063708"),
    ("conclusion",    "结语：回归唯独圣经的彻底性",          "",          "",         "_Toc229063717"),
    ("appendix",      "附录：家教会启动路线图",              "",          "",         "_Toc229063724"),
    ("guide",         "学习讨论手册",                        "",          "",         "_Toc229063732"),
]

# Navigation order (filenames only)
NAV_ORDER = [s[0] for s in SECTIONS]

# Human-readable short titles for nav
NAV_TITLES = {s[0]: s[1] for s in SECTIONS}

# ---------------------------------------------------------------------------
# Step 4: CSS (Sacred Papyrus theme)
# ---------------------------------------------------------------------------

CSS = """
/* ===== Sacred Papyrus Theme ===== */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg:        #FAFAF5;
  --text:      #1C1208;
  --muted:     #6B5E4E;
  --accent:    #8B3A1B;
  --accent2:   #4A6741;
  --border:    #D4C9B8;
  --quote-bg:  #F5EDD5;
  --sidebar-w: 260px;
  --content-w: 740px;
  --topbar-h:  52px;
  --font-body: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  --font-ui:   'Noto Sans SC', 'PingFang SC', system-ui, sans-serif;
  --font-title:'Playfair Display', 'Noto Serif SC', Georgia, serif;
}

html { scroll-behavior: smooth; }
body {
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-body);
  font-size: 18px;
  line-height: 1.9;
  -webkit-font-smoothing: antialiased;
}

/* ===== Progress bar ===== */
#progress-bar {
  position: fixed;
  top: 0; left: 0;
  height: 3px;
  width: 0%;
  background: var(--accent);
  z-index: 9999;
  transition: width 0.1s linear;
}

/* ===== Overlay (mobile sidebar) ===== */
.overlay {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(28, 18, 8, 0.45);
  z-index: 200;
}
.overlay.active { display: block; }

/* ===== Sidebar ===== */
.sidebar {
  position: fixed;
  top: 0; left: 0; bottom: 0;
  width: var(--sidebar-w);
  background: #F2EDE0;
  border-right: 1px solid var(--border);
  overflow-y: auto;
  z-index: 300;
  display: flex;
  flex-direction: column;
  transition: transform 0.28s cubic-bezier(0.4,0,0.2,1);
}

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 14px 12px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}

.book-title-link {
  font-family: var(--font-ui);
  font-size: 13px;
  font-weight: 600;
  color: var(--accent);
  text-decoration: none;
  line-height: 1.4;
  max-width: 190px;
}
.book-title-link:hover { text-decoration: underline; }

.close-btn {
  background: none;
  border: none;
  color: var(--muted);
  font-size: 18px;
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 4px;
  display: none; /* shown on mobile */
}
.close-btn:hover { background: var(--border); }

/* TOC tree */
.toc-tree {
  padding: 10px 0 20px;
  flex: 1;
}

.toc-part {
  padding: 8px 14px 2px;
  font-family: var(--font-ui);
  font-size: 11px;
  font-weight: 700;
  color: var(--accent);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-top: 6px;
}

.toc-item {
  display: block;
  padding: 5px 14px 5px 20px;
  font-family: var(--font-ui);
  font-size: 13px;
  color: var(--text);
  text-decoration: none;
  border-left: 3px solid transparent;
  line-height: 1.45;
  transition: background 0.15s, border-color 0.15s;
}
.toc-item:hover {
  background: rgba(139,58,27,0.07);
  border-left-color: var(--border);
}
.toc-item.active {
  background: rgba(139,58,27,0.1);
  border-left-color: var(--accent);
  color: var(--accent);
  font-weight: 600;
}

/* ===== Main layout ===== */
.layout {
  margin-left: var(--sidebar-w);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* ===== Topbar ===== */
.topbar {
  position: sticky;
  top: 0;
  height: var(--topbar-h);
  background: rgba(250,250,245,0.92);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  padding: 0 20px;
  gap: 12px;
  z-index: 100;
}

.hamburger {
  background: none;
  border: none;
  font-size: 20px;
  color: var(--text);
  cursor: pointer;
  padding: 4px 6px;
  border-radius: 4px;
  display: none; /* hidden on desktop */
  flex-shrink: 0;
}
.hamburger:hover { background: var(--border); }

.topbar-title {
  font-family: var(--font-ui);
  font-size: 14px;
  color: var(--muted);
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chapter-nav {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.nav-btn {
  font-family: var(--font-ui);
  font-size: 13px;
  color: var(--accent);
  text-decoration: none;
  padding: 5px 12px;
  border: 1px solid var(--border);
  border-radius: 20px;
  background: transparent;
  transition: background 0.15s, border-color 0.15s;
  white-space: nowrap;
}
.nav-btn:hover {
  background: rgba(139,58,27,0.08);
  border-color: var(--accent);
}
.nav-btn.disabled {
  color: var(--border);
  pointer-events: none;
}

/* ===== Content area ===== */
.content {
  flex: 1;
  max-width: var(--content-w);
  margin: 0 auto;
  padding: 48px 32px 80px;
  width: 100%;
}

/* ===== Chapter header ===== */
.chapter-header {
  margin-bottom: 40px;
  padding-bottom: 28px;
  border-bottom: 2px solid var(--border);
}

.chapter-label {
  font-family: var(--font-ui);
  font-size: 12px;
  font-weight: 700;
  color: var(--accent);
  text-transform: uppercase;
  letter-spacing: 0.1em;
  margin-bottom: 12px;
}

.chapter-title {
  font-family: var(--font-title);
  font-size: clamp(1.6rem, 3vw, 2.4rem);
  font-weight: 700;
  color: var(--text);
  line-height: 1.3;
  margin-bottom: 8px;
}

.chapter-subtitle {
  font-size: 15px;
  color: var(--muted);
  font-style: italic;
}

/* ===== Body text (from Word) ===== */
.body-text {
  font-size: 18px;
  line-height: 1.9;
}

/* Headings inside article */
.body-text h1 {
  font-family: var(--font-title);
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--text);
  margin: 2rem 0 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
}

.body-text h2 {
  font-family: var(--font-title);
  font-size: 1.45rem;
  font-weight: 700;
  color: var(--text);
  margin: 1.8rem 0 0.8rem;
}

.body-text h3 {
  font-family: var(--font-ui);
  font-size: 1.15rem;
  font-weight: 600;
  color: var(--accent);
  margin: 1.5rem 0 0.6rem;
}

.body-text h4, .body-text h5 {
  font-family: var(--font-ui);
  font-size: 1rem;
  font-weight: 600;
  color: var(--muted);
  margin: 1.2rem 0 0.5rem;
}

/* Paragraphs */
.body-text p,
.body-text .MsoBodyText,
.body-text .MsoNormal {
  margin-bottom: 1.1em;
  text-align: justify;
  text-indent: 2em;
}

/* Blockquotes / MsoQuote */
.body-text blockquote,
.body-text .MsoQuote {
  margin: 1.5em 0;
  padding: 14px 20px 14px 24px;
  background: var(--quote-bg);
  border-left: 3px solid var(--accent);
  color: var(--muted);
  font-size: 0.97em;
  font-style: italic;
  text-indent: 0;
}

/* Tables */
.body-text table {
  width: 100%;
  border-collapse: collapse;
  margin: 1.5em 0;
  font-size: 0.95em;
}
.body-text td, .body-text th {
  border: 1px solid var(--border);
  padding: 8px 12px;
  vertical-align: top;
}
.body-text th {
  background: var(--quote-bg);
  font-weight: 600;
}

/* Links within content */
.body-text a {
  color: var(--accent);
  text-decoration: none;
  border-bottom: 1px dotted var(--accent);
}
.body-text a:hover { border-bottom-style: solid; }

/* Images */
.body-text img {
  max-width: 100%;
  height: auto;
  display: block;
  margin: 1.5em auto;
}

/* TOC sections at start of some chapters */
.body-text .MsoToc1,
.body-text .MsoToc2,
.body-text .MsoToc3 {
  text-indent: 0;
  font-size: 0.92em;
  color: var(--muted);
  margin-bottom: 0.3em;
}
.body-text .MsoToc1 { font-weight: 600; margin-top: 0.8em; }
.body-text .MsoToc2 { padding-left: 1.5em; }
.body-text .MsoToc3 { padding-left: 3em; }

/* ===== Chapter footer ===== */
.chapter-footer {
  margin-top: 60px;
  padding-top: 24px;
  border-top: 1px solid var(--border);
}

.chapter-nav-footer {
  display: flex;
  justify-content: space-between;
  gap: 16px;
}

.chapter-nav-footer a {
  font-family: var(--font-ui);
  font-size: 14px;
  color: var(--accent);
  text-decoration: none;
  padding: 8px 16px;
  border: 1px solid var(--border);
  border-radius: 6px;
  transition: background 0.15s;
}
.chapter-nav-footer a:hover { background: var(--quote-bg); }

/* ===== Back to top ===== */
.back-to-top {
  position: fixed;
  bottom: 28px;
  right: 28px;
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: var(--accent);
  color: #fff;
  border: none;
  font-size: 18px;
  cursor: pointer;
  opacity: 0;
  transform: translateY(12px);
  transition: opacity 0.25s, transform 0.25s;
  z-index: 500;
  display: flex;
  align-items: center;
  justify-content: center;
}
.back-to-top.visible {
  opacity: 1;
  transform: translateY(0);
}
.back-to-top:hover { background: #6b2c12; }

/* ===== Responsive ===== */
@media (max-width: 1024px) {
  .sidebar {
    transform: translateX(-100%);
  }
  .sidebar.open {
    transform: translateX(0);
    box-shadow: 4px 0 24px rgba(28,18,8,0.18);
  }
  .close-btn { display: block; }
  .layout { margin-left: 0; }
  .hamburger { display: block; }
}

@media (max-width: 768px) {
  .content {
    padding: 32px 18px 60px;
  }
  .chapter-title { font-size: 1.5rem; }
  .body-text { font-size: 16px; }
  .nav-btn { font-size: 12px; padding: 4px 10px; }
  .chapter-nav-footer { flex-direction: column; }
  .chapter-nav-footer a { text-align: center; }
}

/* ===== Index / cover page ===== */
.cover-hero {
  max-width: 680px;
  margin: 60px auto 0;
  padding: 0 32px;
  text-align: center;
}

.cover-decoration {
  font-size: 2rem;
  color: var(--border);
  letter-spacing: 0.5em;
  margin-bottom: 24px;
}

.cover-main-title {
  font-family: var(--font-title);
  font-size: clamp(2rem, 6vw, 3.6rem);
  font-weight: 700;
  color: var(--text);
  line-height: 1.2;
  margin-bottom: 16px;
}

.cover-sub-title {
  font-family: var(--font-ui);
  font-size: 1rem;
  color: var(--muted);
  letter-spacing: 0.15em;
  margin-bottom: 32px;
}

.cover-tagline {
  font-size: 1rem;
  color: var(--muted);
  font-style: italic;
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
  padding: 16px 0;
  margin-bottom: 48px;
}

.cover-toc {
  max-width: 680px;
  margin: 0 auto 80px;
  padding: 0 32px;
}

.cover-toc h2 {
  font-family: var(--font-title);
  font-size: 1.3rem;
  color: var(--text);
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 2px solid var(--border);
}

.cover-part {
  margin-bottom: 24px;
}

.cover-part-title {
  font-family: var(--font-ui);
  font-size: 13px;
  font-weight: 700;
  color: var(--accent);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 8px;
  margin-top: 20px;
}

.cover-toc-item {
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding: 6px 0;
  border-bottom: 1px dotted var(--border);
  text-decoration: none;
  color: var(--text);
  font-family: var(--font-body);
  font-size: 15px;
  transition: color 0.15s;
}
.cover-toc-item:hover { color: var(--accent); }
.cover-toc-item .item-num {
  font-family: var(--font-ui);
  font-size: 12px;
  color: var(--muted);
  flex-shrink: 0;
  min-width: 2em;
  text-align: right;
}
.cover-toc-item .item-title { flex: 1; }
"""

# ---------------------------------------------------------------------------
# Step 5: JavaScript
# ---------------------------------------------------------------------------

JS = """
// Progress bar
function updateProgress() {
  var scrollTop = window.scrollY || document.documentElement.scrollTop;
  var docHeight = document.documentElement.scrollHeight - window.innerHeight;
  var pct = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
  document.getElementById('progress-bar').style.width = pct + '%';
}

// Back to top
function scrollToTop() {
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function updateBackToTop() {
  var btn = document.getElementById('backToTop');
  if (!btn) return;
  if (window.scrollY > 300) {
    btn.classList.add('visible');
  } else {
    btn.classList.remove('visible');
  }
}

// Sidebar
function toggleSidebar() {
  var sidebar = document.getElementById('sidebar');
  var overlay = document.getElementById('overlay');
  sidebar.classList.toggle('open');
  overlay.classList.toggle('active');
}

function closeSidebar() {
  var sidebar = document.getElementById('sidebar');
  var overlay = document.getElementById('overlay');
  sidebar.classList.remove('open');
  overlay.classList.remove('active');
}

// localStorage reading position
function saveScrollPosition() {
  try {
    var key = 'book_pos_' + window.location.pathname.split('/').pop();
    localStorage.setItem(key, window.scrollY);
  } catch(e) {}
}

function restoreScrollPosition() {
  try {
    var key = 'book_pos_' + window.location.pathname.split('/').pop();
    var pos = localStorage.getItem(key);
    if (pos) {
      window.scrollTo(0, parseInt(pos, 10));
    }
  } catch(e) {}
}

window.addEventListener('scroll', function() {
  updateProgress();
  updateBackToTop();
  saveScrollPosition();
}, { passive: true });

window.addEventListener('load', function() {
  updateProgress();
  restoreScrollPosition();
});

// Close sidebar on resize to desktop
window.addEventListener('resize', function() {
  if (window.innerWidth > 1024) {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('overlay').classList.remove('active');
  }
});
"""

# ---------------------------------------------------------------------------
# Step 6: TOC tree HTML (sidebar)
# ---------------------------------------------------------------------------

TOC_STRUCTURE = [
    # (group_label, [(filename, short_title), ...])
    ("前言 / 导论", [
        ("preface",      "前言：教会论本体的回归"),
        ("keywords",     "关键术语简释"),
        ("introduction", "导言：从形式的困境到国度的呼唤"),
    ]),
    ("第一部 解构与危机", [
        ("part1",        "第一章 身份的迷失"),
    ]),
    ("第二部 本体与根基", [
        ("chapter02",    "第二章 寻找蓝图"),
        ("chapter03",    "第三章 上帝的计划与使命"),
        ("chapter04",    "第四章 神圣的原型：Oikos"),
        ("chapter05",    "第五章 国度社群：Koinonia"),
    ]),
    ("第三部 国度的动态扩张", [
        ("chapter06",    "第六章 救赎史的轨迹"),
        ("chapter07",    "第七章 动态的策略"),
    ]),
    ("第四部 治理与秩序：Oikonomia", [
        ("chapter08",    "第八章 Oikonomia（上）"),
        ("chapter09",    "第九章 Oikonomia（下）"),
        ("chapter10",    "第十章 国度的权能"),
    ]),
    ("第五部 实践与生活", [
        ("chapter11",    "第十一章 祭坛的转移"),
        ("chapter12",    "第十二章 神圣爱宴"),
        ("chapter13",    "第十三章 互动式聚会"),
        ("chapter14",    "第十四章 从孤立到联结"),
        ("chapter15",    "第十五章 功能的分化与协作"),
    ]),
    ("结语 / 附录", [
        ("conclusion",   "结语：回归唯独圣经的彻底性"),
        ("appendix",     "附录：家教会启动路线图"),
        ("guide",        "学习讨论手册"),
    ]),
]


def build_sidebar_toc(current_filename: str) -> str:
    parts = []
    for group_label, items in TOC_STRUCTURE:
        parts.append(f'<div class="toc-part">{group_label}</div>\n')
        for fname, title in items:
            active = ' active' if fname == current_filename else ''
            parts.append(
                f'<a href="{fname}.html" class="toc-item{active}">{title}</a>\n'
            )
    return "".join(parts)


# ---------------------------------------------------------------------------
# Step 7: Full page HTML builder
# ---------------------------------------------------------------------------

def build_page(
    filename: str,
    title: str,
    part_label: str,
    chapter_label: str,
    body_html: str,
    prev_file: str | None,
    next_file: str | None,
) -> str:
    prev_btn = (
        f'<a href="{prev_file}.html" class="nav-btn prev-btn">&#8592; 上一章</a>'
        if prev_file else
        '<span class="nav-btn disabled">&#8592; 上一章</span>'
    )
    next_btn = (
        f'<a href="{next_file}.html" class="nav-btn next-btn">下一章 &#8594;</a>'
        if next_file else
        '<span class="nav-btn disabled">下一章 &#8594;</span>'
    )

    footer_prev = (
        f'<a href="{prev_file}.html">&#8592; {NAV_TITLES[prev_file]}</a>'
        if prev_file else '<span></span>'
    )
    footer_next = (
        f'<a href="{next_file}.html">{NAV_TITLES[next_file]} &#8594;</a>'
        if next_file else '<span></span>'
    )

    sidebar_toc = build_sidebar_toc(filename)

    chapter_label_html = (
        f'<div class="chapter-label">{chapter_label}</div>'
        if chapter_label else ""
    )
    part_sub = (
        f'<p class="chapter-subtitle">{part_label}</p>'
        if part_label else ""
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} — 家教会的本体论革命</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&family=Noto+Sans+SC:wght@400;500;600&family=Playfair+Display:ital,wght@0,700;1,400&display=swap" rel="stylesheet">
  <style>{CSS}</style>
</head>
<body>

<!-- Progress bar -->
<div id="progress-bar"></div>

<!-- Overlay -->
<div class="overlay" id="overlay" onclick="closeSidebar()"></div>

<!-- Sidebar -->
<nav class="sidebar" id="sidebar" aria-label="目录">
  <div class="sidebar-header">
    <a href="index.html" class="book-title-link">家教会的本体论革命</a>
    <button class="close-btn" onclick="closeSidebar()" aria-label="关闭目录">✕</button>
  </div>
  <div class="toc-tree">
{sidebar_toc}
  </div>
</nav>

<!-- Main layout -->
<div class="layout">

  <!-- Topbar -->
  <header class="topbar">
    <button class="hamburger" onclick="toggleSidebar()" aria-label="打开目录">&#9776;</button>
    <span class="topbar-title">家教会的本体论革命</span>
    <div class="chapter-nav">
      {prev_btn}
      {next_btn}
    </div>
  </header>

  <!-- Content -->
  <main class="content" id="main-content">
    <div class="chapter-header">
      {chapter_label_html}
      <h1 class="chapter-title">{title}</h1>
      {part_sub}
    </div>

    <article class="body-text" lang="zh-CN">
{body_html}
    </article>

    <footer class="chapter-footer">
      <div class="chapter-nav-footer">
        {footer_prev}
        <a href="index.html">&#8801; 目录</a>
        {footer_next}
      </div>
    </footer>
  </main>

</div>

<!-- Back to top -->
<button class="back-to-top" id="backToTop" onclick="scrollToTop()" aria-label="回到顶部">&#8679;</button>

<script>
{JS}
</script>

</body>
</html>"""


# ---------------------------------------------------------------------------
# Step 8: Index / cover page
# ---------------------------------------------------------------------------

def build_index_page() -> str:
    cover_toc_html = []
    for group_label, items in TOC_STRUCTURE:
        cover_toc_html.append(f'<div class="cover-part-title">{group_label}</div>')
        for fname, title in items:
            cover_toc_html.append(
                f'<a href="{fname}.html" class="cover-toc-item">'
                f'<span class="item-title">{title}</span>'
                f'</a>'
            )

    toc_block = "\n".join(cover_toc_html)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>家教会的本体论革命 — 目录</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&family=Noto+Sans+SC:wght@400;500;600&family=Playfair+Display:ital,wght@0,700;1,400&display=swap" rel="stylesheet">
  <style>
  {CSS}

  /* Cover-specific overrides */
  body {{ padding-top: 0; }}
  .cover-page {{ padding-top: 20px; }}
  </style>
</head>
<body class="cover-page">

<!-- Cover hero -->
<div class="cover-hero">
  <div class="cover-decoration">&#10022; &#10022; &#10022;</div>
  <h1 class="cover-main-title">家教会的本体论革命</h1>
  <div class="cover-sub-title">OIKOS &middot; KOINONIA &middot; OIKONOMIA</div>
  <p class="cover-tagline">
    从圣经神学出发，重探家庭教会的本体根基与国度使命
  </p>
  <p style="font-family:var(--font-ui);font-size:13px;color:var(--muted);margin-bottom:40px;">
    294页 &nbsp;·&nbsp; 约13万字 &nbsp;·&nbsp; 面向中国家教会读者
  </p>
  <a href="preface.html" style="display:inline-block;padding:12px 32px;background:var(--accent);color:#fff;font-family:var(--font-ui);font-size:15px;text-decoration:none;border-radius:6px;letter-spacing:0.05em;">
    开始阅读 &rarr;
  </a>
</div>

<!-- Cover TOC -->
<div class="cover-toc">
  <h2>目录</h2>
  {toc_block}
</div>

</body>
</html>"""


# ---------------------------------------------------------------------------
# Step 9: Main extraction + generation logic
# ---------------------------------------------------------------------------

BLOCK_TAGS = re.compile(r'<(h[1-6]|p|div|section|article|blockquote|ul|ol|table)\b', re.IGNORECASE)


def find_block_start(body_html: str, anchor_pos: int) -> int:
    """Walk backwards from anchor_pos to find the start of the enclosing block element."""
    # Search backwards for block-level opening tags
    # Look up to 2000 chars back to handle deeply nested spans
    search_start = max(0, anchor_pos - 2000)
    region = body_html[search_start:anchor_pos]
    # Find the last block-level opening tag in this region
    last_block = -1
    for m in BLOCK_TAGS.finditer(region):
        last_block = search_start + m.start()
    if last_block >= 0:
        return last_block
    # Fallback: find the nearest < before the anchor
    fallback = body_html.rfind("<", search_start, anchor_pos)
    return fallback if fallback >= 0 else anchor_pos


def extract_sections(body_html: str) -> dict[str, str]:
    """
    Extract raw HTML for each section by slicing between TOC anchors.
    Returns dict: filename -> html_fragment
    """
    # Collect all TOC anchor positions
    positions = []
    for m in re.finditer(r'name="(_Toc\d+)"', body_html):
        positions.append((m.group(1), m.start()))

    # Build a lookup: anchor_id -> position of the name=" token in body_html
    anchor_pos = {anchor_id: pos for anchor_id, pos in positions}

    results = {}

    for i, (fname, title, part_label, chap_label, start_anchor) in enumerate(SECTIONS):
        if start_anchor not in anchor_pos:
            print(f"  WARNING: anchor {start_anchor} not found for {fname}")
            results[fname] = f"<p>[内容未找到，锚点 {start_anchor} 缺失]</p>"
            continue

        start_char = anchor_pos[start_anchor]
        # Walk back to encompass the full block element that contains this anchor
        block_start = find_block_start(body_html, start_char)

        # Find the end: the block start of the next section's first anchor
        if i + 1 < len(SECTIONS):
            next_anchor = SECTIONS[i + 1][4]
            if next_anchor in anchor_pos:
                next_char = anchor_pos[next_anchor]
                end_pos = find_block_start(body_html, next_char)
            else:
                end_pos = len(body_html)
        else:
            end_pos = len(body_html)

        fragment = body_html[block_start:end_pos]
        results[fname] = fragment

    return results


def main():
    print("Reading and decoding MHT file...")
    full_html = decode_mht(MHT_PATH)
    print(f"  Full HTML length: {len(full_html):,} chars")

    # Extract body
    body_start = full_html.find("<body")
    body_end = full_html.rfind("</body>")
    if body_start < 0 or body_end < 0:
        raise ValueError("Cannot find <body> in decoded HTML")
    body_html = full_html[body_start: body_end + 7]
    print(f"  Body length: {len(body_html):,} chars")

    # Extract sections
    print("Extracting sections...")
    raw_sections = extract_sections(body_html)

    # Clean and verify
    cleaned_sections = {}
    for fname, fragment in raw_sections.items():
        cleaned = clean_word_html(fragment)
        cleaned_sections[fname] = cleaned
        print(f"  {fname}: {len(fragment):,} → {len(cleaned):,} chars")

    # Create output directory
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"\nWriting HTML files to: {OUT_DIR}")

    # Write each section
    for i, (fname, title, part_label, chap_label, _anchor) in enumerate(SECTIONS):
        prev_file = SECTIONS[i - 1][0] if i > 0 else None
        next_file = SECTIONS[i + 1][0] if i < len(SECTIONS) - 1 else None

        body = cleaned_sections.get(fname, "<p>[内容提取失败]</p>")
        page_html = build_page(fname, title, part_label, chap_label, body, prev_file, next_file)

        out_path = os.path.join(OUT_DIR, f"{fname}.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(page_html)
        print(f"  Written: {fname}.html ({len(page_html):,} bytes)")

    # Write index
    index_html = build_index_page()
    index_path = os.path.join(OUT_DIR, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(index_html)
    print(f"  Written: index.html ({len(index_html):,} bytes)")

    total = len(SECTIONS) + 1
    print(f"\nDone! {total} HTML files generated in {OUT_DIR}")


if __name__ == "__main__":
    main()
