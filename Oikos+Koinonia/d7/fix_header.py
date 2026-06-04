#!/usr/bin/env python3
"""
Fix redundant chapter header: strip chapter-label prefix from chapter-title h1.
e.g., label="第二章", title="第二章 寻找蓝图" → title="寻找蓝图"
"""
import re
from pathlib import Path

BOOK_DIR = Path('D:/weiyun/3240330932/project/books/Oikos+Koinonia/d7/book')


def fix_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract chapter-label text
    label_match = re.search(r'<div class="chapter-label">([^<]+)</div>', content)
    if not label_match:
        return False

    label_text = label_match.group(1).strip()

    # Find chapter-title h1 that starts with the same label text
    title_pattern = re.compile(
        r'(<h1 class="chapter-title">)(' + re.escape(label_text) + r'[\s　·\-—:：]+)(.*?)(</h1>)',
        re.DOTALL
    )
    title_match = title_pattern.search(content)
    if not title_match:
        return False

    full_match = title_match.group(0)
    new_title = title_match.group(1) + title_match.group(3) + title_match.group(4)
    new_content = content.replace(full_match, new_title, 1)

    if new_content != content:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        stripped = title_match.group(2)
        remaining = title_match.group(3)
        print(f'  [OK] "{label_text}" + "{stripped.strip()}" -> "{remaining}"')
        return True

    return False


if __name__ == '__main__':
    html_files = sorted(BOOK_DIR.glob('*.html'))
    print(f'Processing {len(html_files)} files in {BOOK_DIR}\n')

    changed = 0
    for html_file in html_files:
        print(f'{html_file.name}:')
        if fix_file(html_file):
            changed += 1
        else:
            print(f'  [-] No change')

    print(f'\nDone. {changed}/{len(html_files)} files updated.')
