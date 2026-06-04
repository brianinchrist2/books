#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Structural assertions for v2_complete.docx.
Run after build_docx.py to verify correctness.
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from docx import Document
from docx.oxml.ns import qn

DOCX_PATH = 'v2_complete.docx'


def check(condition, msg_pass, msg_fail):
    if condition:
        print(f'  PASS  {msg_pass}')
    else:
        print(f'  FAIL  {msg_fail}')
    return condition


def main():
    d = Document(DOCX_PATH)
    all_pass = True

    print(f'\n=== Structural check: {DOCX_PATH} ===\n')

    # 1. Heading styles usage
    heading_counts = {}
    for p in d.paragraphs:
        sn = p.style.name
        if sn.startswith('Heading '):
            heading_counts[sn] = heading_counts.get(sn, 0) + 1

    all_pass &= check(heading_counts.get('Heading 1', 0) >= 6,
                      f"Heading 1 count={heading_counts.get('Heading 1',0)} (>=6 parts+preface+prologue+etc)",
                      f"Heading 1 count={heading_counts.get('Heading 1',0)}, expected >=6")
    all_pass &= check(heading_counts.get('Heading 2', 0) >= 15,
                      f"Heading 2 count={heading_counts.get('Heading 2',0)} (>=15 chapters)",
                      f"Heading 2 count={heading_counts.get('Heading 2',0)}, expected >=15")
    all_pass &= check(heading_counts.get('Heading 3', 0) >= 40,
                      f"Heading 3 count={heading_counts.get('Heading 3',0)} (>=40 sections)",
                      f"Heading 3 count={heading_counts.get('Heading 3',0)}, expected >=40")

    # 2. Normal style usage rate < 70% (down from 100%)
    normal_count = sum(1 for p in d.paragraphs if p.style.name == 'Normal')
    total = len(d.paragraphs)
    normal_pct = normal_count / total * 100
    all_pass &= check(normal_pct < 70,
                      f"Normal style rate={normal_pct:.1f}% (<70%)",
                      f"Normal style rate={normal_pct:.1f}%, expected <70%")

    # 3. TOC field exists
    has_toc = False
    for p in d.paragraphs:
        xml = p._element.xml
        if 'TOC' in xml and 'instrText' in xml:
            has_toc = True
            break
    all_pass &= check(has_toc, 'TOC field found in document', 'No TOC field found -- expected { TOC ... } field')

    # 4. No bullet-list paragraphs in main TOC position (first 50 paras)
    bullet_in_front_matter = sum(
        1 for p in d.paragraphs[:50]
        if p.text.strip().startswith(('\u2022 ', '- '))
    )
    all_pass &= check(bullet_in_front_matter == 0,
                      'No bullet items in first 50 paragraphs (TOC area clean)',
                      f'{bullet_in_front_matter} bullet items still in first 50 paragraphs')

    # 5. PAGE field in footer
    has_page_field = False
    for section in d.sections:
        for para in section.footer.paragraphs:
            if 'PAGE' in para._element.xml:
                has_page_field = True
                break
    all_pass &= check(has_page_field, 'PAGE field found in footer', 'No PAGE field in footer')

    print()
    print('ALL PASS' if all_pass else 'SOME CHECKS FAILED')
    return 0 if all_pass else 1


if __name__ == '__main__':
    sys.exit(main())
