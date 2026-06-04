#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build the full English DOCX from the translated files in en/.
Mirrors build_docx.py but targets the English translation.
Output: v2_complete_en.docx
"""

import os
import sys
from markdown_to_docx import MarkdownToDocxConverter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EN_DIR = os.path.join(BASE_DIR, "en")
OUTPUT_DOCX = os.path.join(BASE_DIR, "v2_complete_en.docx")
STUDY_GUIDE_MD = os.path.join(EN_DIR, "v2_20_study_discussion_guide.md")

FILE_ORDER = [
    "v2_00_contents.md",       # replaced by Word TOC field
    "v2_00_preface.md",
    "v2_02_introduction.md",
    "v2_03_ch01_lost_identity.md",
    "v2_04_ch02_searching_for_the_blueprint.md",
    "v2_05_ch03_gods_plan_and_mission.md",
    "v2_06_ch04_the_divine_prototype.md",
    "v2_07_ch05_ecology_of_kingdom_community.md",
    "v2_08_ch06_trajectory_of_redemptive_history.md",
    "v2_09_ch07_dynamic_strategy.md",
    "v2_10_ch08_oikonomia_part1.md",
    "v2_11_ch09_oikonomia_part2.md",
    "v2_12_ch10_power_of_the_kingdom.md",
    "v2_13_ch11_transfer_of_the_altar.md",
    "v2_14_ch12_sacred_love_feast.md",
    "v2_15_ch13_interactive_gathering.md",
    "v2_16_ch14_from_isolation_to_connection.md",
    "v2_17_ch15_functional_differentiation_and_collaboration.md",
    "v2_18_conclusion.md",
    "v2_19_appendix_house_church_startup_roadmap.md",
]


def build_full_book_docx():
    """Walk FILE_ORDER, merging all chapters (and study guide if present) into one DOCX."""
    file_paths = [os.path.join(EN_DIR, fn) for fn in FILE_ORDER]

    print(f"[DOCX] Building English book ({len(FILE_ORDER)} files)...")
    converter = MarkdownToDocxConverter()

    # Cover page
    converter.builder.add_cover_page(
        title="The Ecclesiological Revolution of the House Church",
        subtitle="The Biblical Blueprint of Oikos, Koinonia, and Oikonomia",
        tagline='Returning to "the pattern shown on the mountain"',
        author='Wang Cao'
    )

    # TOC field (replaces hand-written contents file)
    converter.builder.add_toc_page()
    print("[TOC] Inserted Word TOC field (replacing v2_00_contents.md)")

    # Main chapters
    TOC_FILE = 'v2_00_contents.md'
    for fp in file_paths:
        basename = os.path.basename(fp)
        if basename == TOC_FILE:
            print(f"[skip] {basename} -> replaced by Word TOC field")
            continue
        if os.path.exists(fp):
            print(f"[merge] {basename}")
            converter.process_file(fp)
        else:
            print(f"[skip] {basename} (not found)")

    # Study guide (optional — included only if translation is ready)
    if os.path.exists(STUDY_GUIDE_MD):
        print(f"[merge] {os.path.basename(STUDY_GUIDE_MD)}")
        converter.builder.doc.add_page_break()
        converter.study_guide_mode = True
        converter.process_file(STUDY_GUIDE_MD)
    else:
        print(f"[skip] study guide not present: {STUDY_GUIDE_MD}")

    # Save
    print(f"Saving to: {OUTPUT_DOCX}")
    converter.builder.save(OUTPUT_DOCX)
    print(f"Book DOCX complete! Chapters: {converter.chapter_count}  Parts: {converter.part_count}")

    if os.path.exists(OUTPUT_DOCX):
        size = os.path.getsize(OUTPUT_DOCX) // 1024
        print(f"[DOCX] Done -> {OUTPUT_DOCX}  ({size} KB)")
    else:
        print("[DOCX] Build failed: output file not found")
        sys.exit(1)


if __name__ == "__main__":
    build_full_book_docx()
