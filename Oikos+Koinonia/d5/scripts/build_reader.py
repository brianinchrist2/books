#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将 pandoc 生成的 v2_complete.html 重构为单页专业阅读器。
- 左侧固定目录（可折叠）+ 右侧滚动内容
- 古典温暖配色 + 中文排版优化
- 进度条、目录跟踪、脚注悬浮等交互功能
"""

import re
import os
from html.parser import HTMLParser
from pathlib import Path

BASE_DIR = Path(__file__).parent
INPUT_HTML = BASE_DIR / "v2_complete.html"
OUTPUT_HTML = BASE_DIR / "v2_reader.html"

# ============================================================================
# 第一步：解析原 HTML，提取目录和正文
# ============================================================================

def extract_toc_and_content(html_file):
    """从 v2_complete.html 中提取目录 HTML 和正文内容"""
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取 <nav id="TOC">...</nav>
    toc_match = re.search(r'<nav id="TOC"[^>]*>.*?</nav>', content, re.DOTALL)
    toc_html = toc_match.group(0) if toc_match else ""

    # 提取 <section id="footnotes">...</section>
    footnotes_match = re.search(r'<section id="footnotes"[^>]*>.*?</section>', content, re.DOTALL)
    footnotes_html = footnotes_match.group(0) if footnotes_match else ""

    # 提取 TOC 之后、footnotes 之前的正文
    toc_end = content.find('</nav>') + len('</nav>')
    footnotes_start = content.find('<section id="footnotes">')

    body_content = content[toc_end:footnotes_start].strip()

    # 提取 <title> 和 metadata
    title_match = re.search(r'<title>(.*?)</title>', content)
    title = title_match.group(1) if title_match else "家教会的本体论革命"

    return {
        'toc_html': toc_html,
        'body_html': body_content,
        'footnotes_html': footnotes_html,
        'title': title,
        'original_html': content
    }

# ============================================================================
# 第二步：清理并保留原始目录结构
# ============================================================================

def prepare_toc_html(toc_html):
    """
    保留原始 TOC 的完整嵌套结构，清理 id 属性，增强可读性。
    原始结构已由 pandoc 正确组织，JavaScript 直接处理折叠。
    """
    # 移除所有 id="toc-..." 属性，保留 href
    cleaned = re.sub(r'\s+id="toc-[^"]*"', '', toc_html)

    # 简化多余空白但保留结构
    cleaned = re.sub(r'\n\s+', '\n', cleaned)

    return cleaned

# ============================================================================
# 第四步：生成完整 HTML 文档
# ============================================================================

def generate_reader_html(toc_html, body_html, footnotes_html):
    """生成最终的单页阅读器 HTML"""

    # 将原始目录 HTML 放入侧栏 (已由 pandoc 正确组织，无需重新解析)
    toc_sidebar = f'''<nav id="toc-sidebar">
    <div class="book-title">家教会的本体论革命</div>
    <div class="book-subtitle">Oikos · Koinonia · Oikonomia</div>
    {toc_html}
  </nav>'''

    html = '''<!DOCTYPE html>
<html lang="zh-CN" xml:lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>家教会的本体论革命 - 单页阅读器</title>
  <style>
/* ========== CSS 变量定义 ========== */
:root {
  /* 亮色主题 */
  --bg-primary: #faf8f5;
  --bg-secondary: #f5f0e8;
  --text-primary: #2c1810;
  --text-secondary: #4a3728;
  --text-tertiary: #8b7355;
  --text-light: #6b5a45;
  --accent-color: #8b7355;
  --accent-gradient: linear-gradient(90deg, #8b7355, #c4a265);
  --border-color: #ddd0bd;
  --hover-bg: rgba(139, 115, 85, 0.05);
  --active-bg: rgba(139, 115, 85, 0.1);
}

body[data-theme="dark"] {
  /* 暗色主题 */
  --bg-primary: #1a1a1a;
  --bg-secondary: #2c2c2c;
  --text-primary: #e8e8e8;
  --text-secondary: #d0d0d0;
  --text-tertiary: #a0a0a0;
  --text-light: #909090;
  --accent-color: #c4a265;
  --accent-gradient: linear-gradient(90deg, #c4a265, #d4b870);
  --border-color: #444444;
  --hover-bg: rgba(196, 162, 101, 0.1);
  --active-bg: rgba(196, 162, 101, 0.15);
}

/* ========== 全局样式 ========== */
* { margin: 0; padding: 0; box-sizing: border-box; }

html, body {
  height: 100%;
  width: 100%;
  font-family: "Georgia", "Noto Serif SC", "Source Han Serif SC", "SimSun", serif;
  color: var(--text-primary);
  background: var(--bg-primary);
  transition: background-color 0.3s ease, color 0.3s ease;
}

body {
  display: flex;
  overflow: hidden;
}

/* ========== 进度条 ========== */
#progress-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--border-color);
  z-index: 1000;
}

#progress-bar-fill {
  height: 100%;
  background: var(--accent-gradient);
  width: 0%;
  transition: width 0.1s linear;
  border-radius: 2px;
}

/* ========== 主题切换按钮 ========== */
#theme-toggle {
  position: fixed;
  top: 12px;
  right: 20px;
  z-index: 1001;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  color: var(--text-primary);
  padding: 6px 12px;
  border-radius: 20px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.3s ease;
  font-family: inherit;
  user-select: none;
}

#theme-toggle:hover {
  background: var(--accent-color);
  color: var(--bg-primary);
}

/* ========== 侧栏目录 ========== */
#sidebar {
  width: 280px;
  height: 100vh;
  background: var(--bg-secondary);
  border-right: 1px solid var(--border-color);
  overflow-y: auto;
  position: fixed;
  top: 0;
  left: 0;
  padding: 20px 0;
  z-index: 999;
  transition: background-color 0.3s ease, border-color 0.3s ease;
}

#toc-sidebar {
  display: block;
}

.book-title {
  font-size: 14px;
  font-weight: bold;
  color: var(--text-primary);
  padding: 0 16px 4px;
  margin-bottom: 4px;
}

.book-subtitle {
  font-size: 10px;
  color: var(--text-tertiary);
  padding: 0 16px 12px;
  margin-bottom: 12px;
  border-bottom: 1px solid var(--border-color);
  letter-spacing: 2px;
}

/* Pandoc TOC 结构 */
#toc-sidebar ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

#toc-sidebar > nav > ul > li {
  padding: 8px 0;
  margin: 0;
}

#toc-sidebar > nav > ul > li > a {
  display: block;
  padding: 6px 16px;
  color: var(--text-tertiary);
  text-decoration: none;
  font-size: 11px;
  letter-spacing: 0.5px;
  font-weight: 500;
  cursor: pointer;
  user-select: none;
}

#toc-sidebar > nav > ul > li > a:hover {
  background: var(--hover-bg);
}

/* 嵌套层级 */
#toc-sidebar ul ul {
  max-height: 500px;
  overflow: hidden;
  transition: max-height 0.3s ease;
  display: block;
}

#toc-sidebar ul ul li {
  padding: 2px 0;
  margin: 0;
}

#toc-sidebar ul ul a {
  display: block;
  padding: 4px 16px;
  margin-left: 8px;
  color: var(--text-light);
  text-decoration: none;
  font-size: 12px;
  transition: all 0.2s;
}

#toc-sidebar ul ul a:hover {
  color: var(--text-primary);
  background: var(--hover-bg);
}

#toc-sidebar a.active {
  color: var(--text-primary);
  background: var(--active-bg);
  border-left: 2px solid var(--accent-color);
  padding-left: 14px !important;
  font-weight: bold;
}

/* ========== 主内容区 ========== */
#content {
  margin-left: 280px;
  margin-top: 3px;
  width: calc(100% - 280px);
  height: calc(100vh - 3px);
  overflow-y: auto;
  padding: 40px 60px;
  background: var(--bg-primary);
  color: var(--text-primary);
  transition: background-color 0.3s ease, color 0.3s ease;
}

#content-inner {
  max-width: 800px;
  margin: 0 auto;
}

/* ========== 文本排版 ========== */
p {
  font-size: 16px;
  line-height: 1.9;
  margin: 12px 0;
  text-indent: 2em;
  color: var(--text-secondary);
}

h1, h2, h3 {
  color: var(--text-primary);
  margin: 24px 0 12px;
}

h1 {
  font-size: 28px;
  margin-top: 40px;
  padding-top: 20px;
  border-top: 1px solid #ddd0bd;
}

h2 {
  font-size: 20px;
  margin-top: 28px;
}

h3 {
  font-size: 16px;
  margin-top: 20px;
}

/* 文章开头不缩进 */
h1 + p, h2 + p, h3 + p {
  text-indent: 0;
}

section > p:first-child {
  text-indent: 0;
}

/* ========== 引用块 ========== */
blockquote {
  border-left: 3px solid var(--accent-color);
  padding-left: 18px;
  margin: 16px 0;
  color: var(--text-light);
  background: var(--active-bg);
  padding: 12px 18px;
  border-radius: 0 4px 4px 0;
}

blockquote p {
  text-indent: 0;
  font-size: 15px;
  margin: 4px 0;
}

/* ========== 表格 ========== */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 16px 0;
  font-size: 14px;
}

th, td {
  border: 1px solid var(--border-color);
  padding: 8px 12px;
  text-align: left;
  color: var(--text-primary);
}

th {
  background: var(--active-bg);
  color: var(--text-primary);
  font-weight: bold;
}

/* ========== 脚注 ========== */
sup a {
  color: var(--accent-color);
  text-decoration: none;
  cursor: pointer;
  font-weight: bold;
}

sup a:hover {
  text-decoration: underline;
}

/* ========== 脚注悬浮层 ========== */
#footnote-popup {
  position: fixed;
  background: var(--bg-secondary);
  color: var(--text-primary);
  padding: 12px 16px;
  border-radius: 6px;
  font-size: 12px;
  line-height: 1.6;
  max-width: 400px;
  border: 1px solid var(--border-color);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
  display: none;
  z-index: 10000;
  pointer-events: none;
  transition: background-color 0.3s ease, color 0.3s ease;
}

#footnote-popup.show {
  display: block;
}

#footnote-popup em {
  font-style: italic;
}

/* ========== 回到顶部按钮 ========== */
#back-to-top {
  position: fixed;
  bottom: 30px;
  right: 30px;
  width: 44px;
  height: 44px;
  background: var(--accent-gradient);
  color: var(--bg-primary);
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 20px;
  display: none;
  z-index: 999;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(139, 115, 85, 0.3);
}

#back-to-top:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 12px rgba(196, 162, 101, 0.4);
}

#back-to-top.show {
  display: flex;
  align-items: center;
  justify-content: center;
}

/* ========== 列表 ========== */
ul, ol {
  margin: 12px 0 12px 40px;
  color: var(--text-secondary);
}

li {
  margin: 6px 0;
  line-height: 1.8;
}

/* ========== 代码块 ========== */
pre {
  background: var(--active-bg);
  padding: 12px 16px;
  border-radius: 4px;
  overflow-x: auto;
  margin: 12px 0;
  border-left: 3px solid var(--accent-color);
}

code {
  font-family: "Monaco", "Courier New", monospace;
  font-size: 13px;
  color: var(--text-light);
}

/* ========== 响应式 ========== */
@media (max-width: 1200px) {
  #sidebar { width: 240px; }
  #content { margin-left: 240px; width: calc(100% - 240px); }
}

@media (max-width: 768px) {
  #sidebar { display: none; }
  #content { margin-left: 0; width: 100%; padding: 20px 30px; }
  #content-inner { max-width: 100%; }
}

  </style>
</head>
<body>
  <div id="progress-bar">
    <div id="progress-bar-fill"></div>
  </div>

  <button id="theme-toggle" onclick="toggleTheme()">🌙</button>

  <aside id="sidebar">
''' + toc_sidebar + '''
  </aside>

  <main id="content">
    <div id="content-inner">
''' + body_html + '''
''' + footnotes_html + '''
    </div>
  </main>

  <button id="back-to-top" onclick="scrollToTop()">↑</button>
  <div id="footnote-popup"></div>

  <script>
// ========== 主题切换 ==========
function toggleTheme() {
  const html = document.documentElement;
  const currentTheme = html.getAttribute('data-theme');
  const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

  html.setAttribute('data-theme', newTheme);
  localStorage.setItem('theme', newTheme);

  // 更新按钮文本
  const btn = document.getElementById('theme-toggle');
  btn.textContent = newTheme === 'dark' ? '☀️' : '🌙';
}

// 初始化主题
function initTheme() {
  const html = document.documentElement;
  let theme = localStorage.getItem('theme');

  // 如果没有保存的偏好，检查系统偏好
  if (!theme) {
    theme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  html.setAttribute('data-theme', theme);
  const btn = document.getElementById('theme-toggle');
  btn.textContent = theme === 'dark' ? '☀️' : '🌙';
}

// 在页面加载时初始化主题
initTheme();

// ========== 滚动跟踪 ==========
const content = document.getElementById('content');
const toc = document.getElementById('toc-sidebar');

// 收集所有可跟踪的标题
function collectHeadings() {
  return Array.from(document.querySelectorAll('#content-inner h1, #content-inner h2')).map(el => ({
    el: el,
    id: el.id || '',
    text: el.textContent,
    top: el.offsetTop
  }));
}

let headings = collectHeadings();

content.addEventListener('scroll', function() {
  const scrollTop = content.scrollTop;

  // 更新进度条
  const scrollHeight = content.scrollHeight - content.clientHeight;
  const progress = (scrollTop / scrollHeight) * 100;
  document.getElementById('progress-bar-fill').style.width = progress + '%';

  // 更新目录高亮
  let activeHeading = null;
  for (let h of headings) {
    if (h.top <= scrollTop + 100) {
      activeHeading = h;
    } else {
      break;
    }
  }

  // 清除所有高亮
  document.querySelectorAll('#toc-sidebar a.active').forEach(a => a.classList.remove('active'));

  if (activeHeading && activeHeading.id) {
    const activeLink = toc.querySelector(`a[href="#${activeHeading.id}"]`);
    if (activeLink) {
      activeLink.classList.add('active');
      // 确保高亮项在侧栏可见
      activeLink.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  }
});

// ========== 回到顶部 ==========
const backToTopBtn = document.getElementById('back-to-top');

content.addEventListener('scroll', function() {
  if (content.scrollTop > 500) {
    backToTopBtn.classList.add('show');
  } else {
    backToTopBtn.classList.remove('show');
  }
});

function scrollToTop() {
  content.scrollTo({ top: 0, behavior: 'smooth' });
}

// ========== 脚注悬浮 ==========
const footnotePopup = document.getElementById('footnote-popup');

document.addEventListener('click', function(e) {
  // 处理脚注链接
  if (e.target.tagName === 'A' && e.target.href.includes('#fn')) {
    e.preventDefault();
    const fnId = e.target.href.split('#')[1];
    const fnSection = document.querySelector('#content-inner #footnotes');

    if (fnSection) {
      const fnLi = fnSection.querySelector(`#${fnId}`);
      if (fnLi) {
        const text = fnLi.textContent;
        footnotePopup.innerHTML = text;
        footnotePopup.classList.add('show');

        // 定位气泡
        const rect = e.target.getBoundingClientRect();
        footnotePopup.style.left = (rect.left + window.scrollX - 20) + 'px';
        footnotePopup.style.top = (rect.bottom + window.scrollY + 10) + 'px';

        // 自动隐藏
        setTimeout(() => {
          footnotePopup.classList.remove('show');
        }, 5000);
      }
    }
  } else {
    footnotePopup.classList.remove('show');
  }
});

// 避免气泡被隐藏
footnotePopup.addEventListener('click', function(e) {
  e.stopPropagation();
});

  </script>
</body>
</html>
'''

    return html

# ============================================================================
# 主程序
# ============================================================================

if __name__ == "__main__":
    print("[Load] Original HTML...")
    data = extract_toc_and_content(INPUT_HTML)

    print("[Prepare] TOC HTML...")
    toc_html_cleaned = prepare_toc_html(data['toc_html'])

    print("[Generate] Reader HTML...")
    reader_html = generate_reader_html(toc_html_cleaned, data['body_html'], data['footnotes_html'])

    print("[Write] Output file...")
    with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
        f.write(reader_html)

    size_kb = os.path.getsize(OUTPUT_HTML) // 1024
    print(f"\nOK -> {OUTPUT_HTML}  ({size_kb} KB)")
    print(f"Open in browser to read")
