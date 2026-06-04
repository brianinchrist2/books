#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
合并全书 v2_*.md 为单一 Markdown 文件，包含封面与目录。
输出: v2_complete.md

同时生成 EPUB 和 PDF（需要 pandoc + weasyprint/wkhtmltopdf，或使用 html 中转）。
"""

import os
import re
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_MD   = os.path.join(BASE_DIR, "v2_complete.md")
OUTPUT_EPUB = os.path.join(BASE_DIR, "v2_complete.epub")
OUTPUT_PDF  = os.path.join(BASE_DIR, "v2_complete.pdf")
OUTPUT_HTML = os.path.join(BASE_DIR, "v2_complete.html")

# 文件顺序：封面（内联生成）→ 目录 → 前言 → 导言 → 各章 → 结语 → 附录
FILE_ORDER = [
    "v2_00_目录.md",
    "v2_00_前言.md",
    "v2_02_导言.md",
    "v2_03_第一章_身份的迷失.md",
    "v2_04_第二章_寻找蓝图.md",
    "v2_05_第三章_上帝的计划与使命.md",
    "v2_06_第四章_神圣的原型.md",
    "v2_07_第五章_国度社群的生态.md",
    "v2_08_第六章_救赎史的轨迹.md",
    "v2_09_第七章_动态的策略.md",
    "v2_10_第八章_Oikonomia_上.md",
    "v2_11_第九章_Oikonomia_下.md",
    "v2_12_第十章_国度的权能.md",
    "v2_13_第十一章_祭坛的转移.md",
    "v2_14_第十二章_神圣爱宴.md",
    "v2_15_第十三章_互动式聚会.md",
    "v2_16_第十四章_从孤立到联结.md",
    "v2_17_第十五章_功能的分化与协作.md",
    "v2_18_结语.md",
    "v2_19_附录_家教会启动路线图.md",
]

# YAML frontmatter（只放在文件最顶部，供 pandoc 读取元数据）
FRONTMATTER = """\
---
title: "家教会的本体论革命"
lang: zh-CN
toc: true
toc-depth: 2
---
"""

# 封面正文（紧跟 frontmatter，使用 *** 而非 --- 避免 YAML 误解析）
COVER_BODY = """\
<div style="text-align:center; page-break-after: always; margin-top: 4em;">

# 家教会的本体论革命

## Oikos、Koinonia、Oikonomia 的圣经蓝图

* * *

*回归"山上指示的样式"*

* * *

</div>

"""

# 章节之间的分隔（换页）
CHAPTER_BREAK = '\n\n<div style="page-break-before: always;"></div>\n\n'


def read_file(filepath: str) -> str:
    with open(filepath, encoding="utf-8") as f:
        return f.read().strip()


def fix_footnote_ids(content: str, prefix: str) -> str:
    """为脚注标识符添加文件前缀，防止合并后编号冲突。"""
    content = re.sub(
        r'\[\^(\w+)\](?!:)',
        lambda m: f'[^{prefix}_{m.group(1)}]',
        content
    )
    content = re.sub(
        r'\[\^(\w+)\]:',
        lambda m: f'[^{prefix}_{m.group(1)}]:',
        content
    )
    return content


def sanitize_content(content: str) -> str:
    """
    将独立成行的 --- 替换为 * * *，防止 pandoc 把正文中的
    --- 当作 YAML 块分隔符解析。
    """
    # 匹配单独一行的 --- (可含空格)，替换为 * * *
    content = re.sub(r'(?m)^[ \t]*---[ \t]*$', '* * *', content)
    return content


def build_md() -> str:
    """合并所有章节，返回最终 Markdown 文本，并写入 OUTPUT_MD。"""
    chapter_parts = []

    for filename in FILE_ORDER:
        filepath = os.path.join(BASE_DIR, filename)
        if not os.path.exists(filepath):
            print(f"[跳过] 文件不存在: {filename}")
            continue

        match = re.match(r'v2_(\d+)', filename)
        prefix = f"ch{match.group(1)}" if match else filename[:8]

        content = read_file(filepath)
        content = fix_footnote_ids(content, prefix)
        content = sanitize_content(content)
        chapter_parts.append(content)
        print(f"[合并] {filename}")

    body = CHAPTER_BREAK.join(chapter_parts)
    full_text = FRONTMATTER + "\n" + COVER_BODY + body + "\n"

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write(full_text)

    chars = len(full_text)
    lines = full_text.count("\n")
    print(f"\n[MD] {OUTPUT_MD}  字符: {chars:,}  行: {lines:,}")
    return full_text


def build_epub():
    """用 pandoc 生成 EPUB3。"""
    cmd = [
        "pandoc", OUTPUT_MD,
        "-o", OUTPUT_EPUB,
        "--from", "markdown",
        "--to", "epub3",
        "--split-level=1",
        "--toc",
        "--toc-depth=2",
    ]
    print("\n[EPUB] 正在生成...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        size = os.path.getsize(OUTPUT_EPUB) // 1024
        print(f"[EPUB] 完成 → {OUTPUT_EPUB}  ({size} KB)")
    else:
        print(f"[EPUB] 失败:\n{result.stderr}")


def tag_headings(html_path):
    """
    后处理 pandoc 输出的 HTML：
    1. 删除自动生成的标题和 TOC（保留书中自有的目录章节）
    2. 给部、章标题加上语义 class，并在 HTML 中嵌入序号
    """
    with open(html_path, encoding="utf-8") as f:
        html = f.read()

    # 删除 pandoc 自动生成的标题页 <h1 class="title">...</h1>
    html = re.sub(
        r'<h1\s+class="title"[^>]*>.*?</h1>',
        '',
        html,
        flags=re.DOTALL
    )

    # 删除 pandoc 自动生成的 TOC <nav id="TOC">...</nav>
    html = re.sub(
        r'<nav\s+id="TOC"[^>]*>.*?</nav>',
        '',
        html,
        flags=re.DOTALL
    )

    # 罗马数字序号
    part_nums = ['I', 'II', 'III', 'IV', 'V', 'VI']
    part_counter = [0]  # 用列表来模拟可变计数器

    def replace_part_title(match):
        """替换部标题，添加 PARS 装饰"""
        attrs = match.group(1)
        content = match.group(2)
        pars_num = part_nums[part_counter[0]] if part_counter[0] < len(part_nums) else '?'
        part_counter[0] += 1
        return f'<h1{attrs} class="part-title" data-part-num="{pars_num}"><span class="part-num">PARS {pars_num}</span>{content}</h1>'

    html = re.sub(
        r'<h1([^>]*)>(\s*第[一二三四五六七八九十百]+部[^<]*)</h1>',
        replace_part_title,
        html
    )

    # 章序号计数
    chapter_counter = [0]

    def replace_chapter_title(match):
        """替换章标题，添加 CHAPTER 装饰"""
        attrs = match.group(1)
        content = match.group(2)
        chapter_counter[0] += 1
        return f'<h1{attrs} class="chapter-title" data-chapter-num="{chapter_counter[0]}"><span class="chapter-num">CHAPTER {chapter_counter[0]}</span>{content}</h1>'

    html = re.sub(
        r'<h1([^>]*)>(\s*第[一二三四五六七八九十百]+章[^<]*)</h1>',
        replace_chapter_title,
        html
    )

    # 给 "前言" 加 preface-title class（无序号）
    html = re.sub(
        r'<h1([^>]*)>(\s*前言[^<]*)</h1>',
        r'<h1\1 class="preface-title">\2</h1>',
        html
    )

    # 给 "导言" 加 prologue-title class（无序号）
    html = re.sub(
        r'<h1([^>]*)>(\s*导言[^<]*)</h1>',
        r'<h1\1 class="prologue-title">\2</h1>',
        html
    )

    # 给 "结语/附录" 加 chapter-title class（无序号）
    html = re.sub(
        r'<h1([^>]*)>(\s*(结语|附录)[^<]*)</h1>',
        r'<h1\1 class="chapter-title">\2</h1>',
        html
    )

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[清理] 已移除自动大纲并添加语义类与序号")


def build_pdf_via_html():
    """
    pandoc md → html，再用 Playwright Chromium html → pdf。
    中文支持最佳，无需 LaTeX 环境。
    """
    # Step 1: md → html
    css_path = os.path.join(BASE_DIR, "book_print.css")
    cmd_html = [
        "pandoc", OUTPUT_MD,
        "-o", OUTPUT_HTML,
        "--from", "markdown",
        "--to", "html5",
        "--standalone",
        "--toc",
        "--toc-depth=2",
        "--metadata", "lang=zh-CN",
    ]
    if os.path.exists(css_path):
        cmd_html += ["--css", css_path]

    print("\n[HTML] 正在生成中间文件...")
    r1 = subprocess.run(cmd_html, capture_output=True, text=True)
    if r1.returncode != 0:
        print(f"[HTML] 失败:\n{r1.stderr}")
        return

    size_html = os.path.getsize(OUTPUT_HTML) // 1024
    print(f"[HTML] 完成 → {OUTPUT_HTML}  ({size_html} KB)")

    # Step 1.5: 后处理标题标签
    tag_headings(OUTPUT_HTML)

    # Step 2: html → pdf via Playwright Chromium
    try:
        import pathlib
        from playwright.sync_api import sync_playwright

        html_abs = pathlib.Path(OUTPUT_HTML).resolve()
        print("[PDF] 正在用 Playwright Chromium 渲染...")
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(f"file:///{html_abs}", wait_until="networkidle", timeout=120000)
            page.pdf(
                path=OUTPUT_PDF,
                format="A4",
                margin={"top": "2.5cm", "bottom": "2.5cm",
                        "left": "2.5cm", "right": "2.5cm"},
                print_background=True,
            )
            browser.close()

        size_pdf = os.path.getsize(OUTPUT_PDF) // 1024
        print(f"[PDF] 完成 → {OUTPUT_PDF}  ({size_pdf} KB)")

    except ImportError:
        print("[PDF] playwright 未安装。请运行: pip install playwright && playwright install chromium")
        print(f"      或用浏览器打开 {OUTPUT_HTML} 后「打印→另存为PDF」")


def write_css():
    """检查 book_print.css 是否存在，若不存在则报错提示。"""
    css_path = os.path.join(BASE_DIR, "book_print.css")
    if not os.path.exists(css_path):
        print(f"[ERROR] 样式文件不存在: {css_path}")
        print(f"        请确保 book_print.css 文件在项目目录中。")
        sys.exit(1)
    print(f"[CSS] 已加载样式文件 → {css_path}")


def build_md_with_study_guide() -> str:
    """合并全书与学习讨论手册的 Markdown，返回完整的 Markdown 文本。"""
    study_guide_md = os.path.join(BASE_DIR, "v2_20_学习讨论手册.md")

    if not os.path.exists(study_guide_md):
        print(f"[合并] 学习手册 Markdown 不存在，跳过合并")
        return None

    # 读取学习手册内容
    with open(study_guide_md, "r", encoding="utf-8") as f:
        guide_content = f.read().strip()

    # 去掉学习手册的 frontmatter（如果存在）
    if guide_content.startswith("---"):
        parts = guide_content.split("---", 2)
        if len(parts) >= 3:
            guide_content = parts[2].strip()

    # 读取已生成的全书 MD
    with open(OUTPUT_MD, "r", encoding="utf-8") as f:
        book_content = f.read()

    # 在全书末尾添加学习手册，中间加分隔符
    merged_content = book_content + "\n\n" + '<div style="page-break-before: always;"></div>\n\n' + guide_content

    # 保存为合并版本
    merged_md = OUTPUT_MD.replace(".md", "_with_study_guide.md")
    with open(merged_md, "w", encoding="utf-8") as f:
        f.write(merged_content)

    print(f"[合并] 已合并学习手册 Markdown")
    return merged_md


def build_pdf_from_merged_md(merged_md_path):
    """从合并的 Markdown 生成包含学习手册的 PDF。"""
    output_pdf_merged = OUTPUT_PDF.replace(".pdf", "_with_study_guide.pdf")
    output_html_merged = OUTPUT_HTML.replace(".html", "_with_study_guide.html")

    css_path = os.path.join(BASE_DIR, "book_print.css")
    cmd_html = [
        "pandoc", merged_md_path,
        "-o", output_html_merged,
        "--from", "markdown",
        "--to", "html5",
        "--standalone",
        "--toc",
        "--toc-depth=2",
        "--metadata", "lang=zh-CN",
    ]
    if os.path.exists(css_path):
        cmd_html += ["--css", css_path]

    print("\n[HTML] 正在生成合并版本 HTML...")
    r1 = subprocess.run(cmd_html, capture_output=True, text=True)
    if r1.returncode != 0:
        print(f"[HTML] 失败:\n{r1.stderr}")
        return

    size_html = os.path.getsize(output_html_merged) // 1024
    print(f"[HTML] 完成 → {output_html_merged}  ({size_html} KB)")

    # 后处理标题标签
    tag_headings(output_html_merged)

    # 生成 PDF
    try:
        import pathlib
        from playwright.sync_api import sync_playwright

        html_abs = pathlib.Path(output_html_merged).resolve()
        print("[PDF] 正在用 Playwright Chromium 渲染合并版本...")
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(f"file:///{html_abs}", wait_until="networkidle", timeout=120000)
            page.pdf(
                path=output_pdf_merged,
                format="A4",
                margin={"top": "2cm", "bottom": "2.5cm",
                        "left": "2.8cm", "right": "2.8cm"},
                print_background=True,
            )
            browser.close()

        size_pdf = os.path.getsize(output_pdf_merged) // 1024
        print(f"[PDF] 完成 → {output_pdf_merged}  ({size_pdf} KB)")

    except ImportError:
        print("[PDF] playwright 未安装")
        return
    except Exception as e:
        print(f"[PDF] 转换失败: {e}")
        return


if __name__ == "__main__":
    write_css()
    build_md()
    build_epub()
    build_pdf_via_html()

    # 构建包含学习手册的版本
    merged_md = build_md_with_study_guide()
    if merged_md:
        build_pdf_from_merged_md(merged_md)

