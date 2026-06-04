#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 FILE_ORDER 中的 Markdown 文件生成全书 DOCX，样式与 PDF (book_print.css) 保持一致。
输出: v2_complete.docx
"""

import os
import sys
from pathlib import Path
from build_book import FILE_ORDER, BASE_DIR
from markdown_to_docx import MarkdownToDocxConverter

OUTPUT_DOCX = os.path.join(BASE_DIR, "v2_complete.docx")
STUDY_GUIDE_MD = os.path.join(BASE_DIR, "v2_20_学习讨论手册.md")


def build_full_book_docx():
    """遍历 FILE_ORDER，将所有章节及学习讨论手册合并为单一 DOCX。"""
    file_paths = [os.path.join(BASE_DIR, fn) for fn in FILE_ORDER]

    print(f"[DOCX] 开始构建全书 ({len(FILE_ORDER)} 个文件)...")
    converter = MarkdownToDocxConverter()

    # 封面页
    converter.builder.add_cover_page(
        title="家教会的本体论革命",
        subtitle="Oikos、Koinonia、Oikonomia 的圣经蓝图",
        tagline='回归\u201c山上指示的样式\u201d',
        author='作者  王  操'
    )

    # TOC page (replaces v2_00_目录.md hand-written content)
    converter.builder.add_toc_page()
    print("[TOC] 已插入 Word TOC 字段（替代 v2_00_目录.md 手写目录）")

    # 主书内容（不保存，只累积到 builder）
    TOC_FILE = 'v2_00_目录.md'
    for fp in file_paths:
        basename = os.path.basename(fp)
        if basename == TOC_FILE:
            print(f"[跳过] {basename} → 已由 Word TOC 字段替代")
            continue
        if os.path.exists(fp):
            print(f"[合并] {basename}")
            converter.process_file(fp)
        else:
            print(f"[跳过] {basename}")

    # 学习讨论手册
    if os.path.exists(STUDY_GUIDE_MD):
        print(f"[合并] {os.path.basename(STUDY_GUIDE_MD)}")
        converter.builder.doc.add_page_break()
        converter.study_guide_mode = True
        converter.process_file(STUDY_GUIDE_MD)
    else:
        print(f"[跳过] 学习讨论手册不存在: {STUDY_GUIDE_MD}")

    # 保存
    print(f"Saving to: {OUTPUT_DOCX}")
    converter.builder.save(OUTPUT_DOCX)
    print(f"Book DOCX complete! Chapters: {converter.chapter_count}  Parts: {converter.part_count}")

    if os.path.exists(OUTPUT_DOCX):
        size = os.path.getsize(OUTPUT_DOCX) // 1024
        print(f"[DOCX] 完成 → {OUTPUT_DOCX}  ({size} KB)")
    else:
        print("[DOCX] 生成失败：文件未找到")
        sys.exit(1)


if __name__ == "__main__":
    build_full_book_docx()
