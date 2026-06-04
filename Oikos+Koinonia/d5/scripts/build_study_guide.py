#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建学习讨论手册的多格式输出 (HTML, EPUB, PDF)
使用与主书相同的样式系统 (book_print.css)
输入: v2_20_学习讨论手册.md
输出: v2_20_学习讨论手册.html / .epub / .pdf
"""

import os
import re
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_MD = os.path.join(BASE_DIR, "v2_20_学习讨论手册.md")
OUTPUT_HTML = os.path.join(BASE_DIR, "v2_20_学习讨论手册.html")
OUTPUT_EPUB = os.path.join(BASE_DIR, "v2_20_学习讨论手册.epub")
OUTPUT_PDF = os.path.join(BASE_DIR, "v2_20_学习讨论手册.pdf")

# YAML frontmatter（简化，仅保留必要元数据）
FRONTMATTER = """\
---
title: "学习讨论手册"
lang: zh-CN
toc: true
toc-depth: 2
---

"""


def add_frontmatter():
    """为 Markdown 文件添加 YAML frontmatter（如果不存在）。"""
    with open(INPUT_MD, "r", encoding="utf-8") as f:
        content = f.read()

    if not content.startswith("---"):
        # 需要添加 frontmatter
        full_content = FRONTMATTER + content
        temp_file = INPUT_MD + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(full_content)
        return temp_file

    return INPUT_MD


def tag_headings(html_path):
    """
    后处理 pandoc 输出的 HTML：
    1. 删除自动生成的标题和 TOC
    2. 添加语义 class 和序号到部/章标题
    """
    with open(html_path, encoding="utf-8") as f:
        html = f.read()

    # 删除 pandoc 自动生成的标题页
    html = re.sub(
        r'<h1\s+class="title"[^>]*>.*?</h1>',
        '',
        html,
        flags=re.DOTALL
    )

    # 删除 pandoc 自动生成的 TOC
    html = re.sub(
        r'<nav\s+id="TOC"[^>]*>.*?</nav>',
        '',
        html,
        flags=re.DOTALL
    )

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[清理] 已移除自动大纲")


def build_html(input_file):
    """使用 pandoc 生成 HTML，并应用 book_print.css。"""
    css_path = os.path.join(BASE_DIR, "book_print.css")
    cmd = [
        "pandoc", input_file,
        "-o", OUTPUT_HTML,
        "--from", "markdown",
        "--to", "html5",
        "--standalone",
        "--toc",
        "--toc-depth=2",
        "--metadata", "lang=zh-CN",
    ]
    if os.path.exists(css_path):
        cmd += ["--css", css_path]

    print("[HTML] 正在生成...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        size = os.path.getsize(OUTPUT_HTML) // 1024
        print(f"[HTML] 完成 → {OUTPUT_HTML}  ({size} KB)")

        # 后处理标题标签
        tag_headings(OUTPUT_HTML)
        return True
    else:
        print(f"[HTML] 失败:\n{result.stderr}")
        return False


def build_epub(input_file):
    """使用 pandoc 生成 EPUB。"""
    cmd = [
        "pandoc", input_file,
        "-o", OUTPUT_EPUB,
        "--from", "markdown",
        "--to", "epub3",
        "--split-level=1",
        "--toc",
        "--toc-depth=2",
    ]

    print("[EPUB] 正在生成...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        size = os.path.getsize(OUTPUT_EPUB) // 1024
        print(f"[EPUB] 完成 → {OUTPUT_EPUB}  ({size} KB)")
        return True
    else:
        print(f"[EPUB] 失败:\n{result.stderr}")
        return False


def build_pdf_via_html():
    """使用 Playwright Chromium 从 HTML 生成 PDF。"""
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
                margin={"top": "0", "bottom": "2.5cm",
                        "left": "2.8cm", "right": "2.8cm"},
                print_background=True,
            )
            browser.close()

        size_pdf = os.path.getsize(OUTPUT_PDF) // 1024
        print(f"[PDF] 完成 → {OUTPUT_PDF}  ({size_pdf} KB)")
        return True

    except ImportError:
        print("[PDF] playwright 未安装。请运行:")
        print("      pip install playwright && playwright install chromium")
        return False
    except Exception as e:
        print(f"[PDF] 转换失败: {e}")
        return False


if __name__ == "__main__":
    if not os.path.exists(INPUT_MD):
        print(f"[错误] 输入文件不存在: {INPUT_MD}")
        sys.exit(1)

    print(f"[开始] 处理 {INPUT_MD}")

    # 添加 frontmatter
    input_file = add_frontmatter()

    # 生成 HTML
    if not build_html(input_file):
        sys.exit(1)

    # 生成 EPUB
    if not build_epub(input_file):
        sys.exit(1)

    # 生成 PDF
    build_pdf_via_html()

    # 清理临时文件
    if input_file != INPUT_MD and os.path.exists(input_file):
        os.remove(input_file)

    print("\n[完成] 所有格式已生成!")
