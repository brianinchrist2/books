#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrapper that invokes the Chinese DOCX build with paths corrected for the
post-reorganization layout (markdown sources now live in ../source, outputs
go to ../outputs).

This wrapper sidesteps the stale BASE_DIR in build_book.py / build_docx.py
without modifying them on master.
"""

import os
import sys

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPTS_DIR, os.pardir))
SOURCE_DIR = os.path.join(PROJECT_ROOT, "source")
OUTPUTS_DIR = os.path.join(PROJECT_ROOT, "outputs")

# Make scripts/ importable as a package-less module set.
sys.path.insert(0, SCRIPTS_DIR)

# Patch BASE_DIR before build_docx imports it.
import build_book  # noqa: E402

build_book.BASE_DIR = SOURCE_DIR

# Now import build_docx and run it with redirected output path.
import build_docx  # noqa: E402

# Redirect output paths.
build_docx.BASE_DIR = SOURCE_DIR
output_filename = "家教会的本体论革命.docx"
build_docx.OUTPUT_DOCX = os.path.join(OUTPUTS_DIR, output_filename)
build_docx.STUDY_GUIDE_MD = os.path.join(SOURCE_DIR, "v2_20_学习讨论手册.md")

# Ensure outputs dir exists.
os.makedirs(OUTPUTS_DIR, exist_ok=True)

if __name__ == "__main__":
    print(f"[zh-wrapper] SOURCE_DIR = {SOURCE_DIR}")
    print(f"[zh-wrapper] OUTPUT     = {build_docx.OUTPUT_DOCX}")
    build_docx.build_full_book_docx()
