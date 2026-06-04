#!/usr/bin/env python3
"""
Fix two issues in generated HTML book files:
1. Remove Word-generated border-left vertical lines on content divs
2. Remove trailing PART/CHAPTER decoration at end of articles (belongs to next page)
"""
import re
import sys
from pathlib import Path

BOOK_DIR = Path('D:/weiyun/3240330932/project/books/Oikos+Koinonia/d7/book')

CSS_FIX = """
/* Fix: Remove Word-generated border-left vertical lines on content divs */
.body-text div[style*="border-left"] {
  border-left: none !important;
  padding-left: 0 !important;
  margin-left: 0 !important;
}
.body-text div[style*="border:"] {
  border: none !important;
}
/* Remove inline borders from Word span elements */
.body-text span[style*="border:solid"] {
  border: none !important;
  padding: 0 !important;
}
.body-text span[style*="border: solid"] {
  border: none !important;
  padding: 0 !important;
}
"""


def remove_trailing_section_decoration(article_html):
    """
    Remove trailing PART/CHAPTER/部/章 decoration pages from article HTML.
    These are Word page headers that belong to the NEXT section but got
    included at the end of the current section due to content slicing.
    """
    # Find ALL page-break markers
    pb_pattern = re.compile(
        r'(?:<br[^>]*(?:page-break-before|page-break-after)[^>]*/?>|'
        r'<span[^>]*(?:page-break-before|page-break-after)[^>]*>[\s\S]*?</span>)',
        re.IGNORECASE
    )

    matches = list(pb_pattern.finditer(article_html))
    if not matches:
        return article_html

    # Try from the LAST page break backwards
    for last_pb in reversed(matches):
        trailing = article_html[last_pb.end():]

        # Strip HTML tags and whitespace to get plain text
        plain = re.sub(r'<!--[\s\S]*?-->', '', trailing)   # remove comments
        plain = re.sub(r'<[^>]+>', ' ', plain)              # remove tags
        plain = re.sub(r'\s+', ' ', plain).strip()

        if not plain:
            # Only whitespace after last page break → remove it
            return article_html[:last_pb.start()]

        # Check if the trailing plain text is ONLY PART/CHAPTER decoration
        # Pattern: optional number + optional PART/CHAPTER label (English or Chinese)
        decoration_only = re.fullmatch(
            r'(?:'
            r'PART\s+[IVX\d]+'             # PART II, PART III, etc.
            r'|CHAPTER\s+\d+'              # CHAPTER 2, CHAPTER 10, etc.
            r'|第[一二三四五六七八九十百千\d]+[部章篇]'  # 第二部, 第三章 etc.
            r'|\d+'                         # just a number (page number)
            r'|\s+'
            r')*',
            plain,
            re.IGNORECASE
        )

        if decoration_only and len(plain) < 50:
            return article_html[:last_pb.start()]

    return article_html


def add_css_fix(content):
    """Add CSS fix to the <style> block in the HTML."""
    # Insert before the last </style> in <head>
    head_end = content.find('</head>')
    if head_end == -1:
        return content

    style_end = content.rfind('</style>', 0, head_end)
    if style_end == -1:
        return content

    return content[:style_end] + CSS_FIX + content[style_end:]


def fix_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        original = f.read()

    content = original

    # Step 1: Add CSS fixes for border-left
    content = add_css_fix(content)

    # Step 2: Remove trailing section decoration from article
    art_open_match = re.search(r'<article[^>]*class="body-text"[^>]*>', content)
    art_close_idx = content.rfind('</article>')

    if art_open_match and art_close_idx > 0:
        art_start = art_open_match.end()
        article_html = content[art_start:art_close_idx]
        cleaned = remove_trailing_section_decoration(article_html)

        if cleaned != article_html:
            content = content[:art_start] + cleaned + content[art_close_idx:]
            print(f'  [trim] Removed trailing decoration ({len(article_html) - len(cleaned)} chars)')

    if content != original:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False


if __name__ == '__main__':
    html_files = sorted(BOOK_DIR.glob('*.html'))
    print(f'Processing {len(html_files)} HTML files in {BOOK_DIR}\n')

    changed = 0
    for html_file in html_files:
        print(f'{html_file.name}:')
        if fix_file(html_file):
            changed += 1
            print(f'  [OK] Fixed')
        else:
            print(f'  [-] No changes needed')

    print(f'\nDone. {changed}/{len(html_files)} files updated.')
