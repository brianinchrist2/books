#!/usr/bin/env python3
"""
Remove the first h1/h2 heading in the article body that duplicates the
generated page header.

Strategy:
- If chapter-label exists (e.g. "第五章"): remove the first article heading
  that CONTAINS that label. This reliably targets chapter h2 while preserving
  PART h1s (which start with "第X部", never "第X章").
- If no chapter-label: normalize quotes/punctuation on both sides and check
  if the heading contains the chapter-title (or vice-versa).
"""
import re
import html as html_module
from pathlib import Path

BOOK_DIR = Path('D:/weiyun/3240330932/project/books/Oikos+Koinonia/d7/book')


def normalize(text):
    """Normalize Unicode quotes and full-width chars for comparison."""
    text = text.replace('“', '"').replace('”', '"')   # curly double → straight
    text = text.replace('‘', "'").replace('’', "'")   # curly single → straight
    text = text.replace('（', '(').replace('）', ')')   # ｢（）｣ → ()
    text = text.replace('：', ':').replace('，', ',')   # ：→: ，→,
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def plain_text(tag_html):
    t = re.sub(r'<!--[\s\S]*?-->', '', tag_html)
    t = re.sub(r'<[^>]+>', '', t)
    t = html_module.unescape(t)
    return re.sub(r'\s+', ' ', t).strip()


def is_duplicate(chapter_label, chapter_title, heading_plain):
    """Return True if heading_plain duplicates the page header."""
    h = normalize(heading_plain)
    if chapter_label:
        # Reliable: label like "第五章" uniquely identifies the chapter heading
        return normalize(chapter_label) in h
    else:
        # No label: use normalized title containment
        ct = normalize(chapter_title)
        return ct in h or h in ct


def fix_file(path):
    content = path.read_text(encoding='utf-8')

    ct_match = re.search(r'<h1 class="chapter-title">(.*?)</h1>', content)
    if not ct_match:
        return False
    chapter_title = ct_match.group(1).strip()

    label_match = re.search(r'<div class="chapter-label">(.*?)</div>', content)
    chapter_label = label_match.group(1).strip() if label_match else ''

    art_open = re.search(r'<article[^>]*class="body-text"[^>]*>', content)
    art_close_idx = content.rfind('</article>')
    if not art_open or art_close_idx < 0:
        return False

    art_start = art_open.end()
    article = content[art_start:art_close_idx]

    heading_pat = re.compile(r'<h[12][^>]*>[\s\S]*?</h[12]>', re.IGNORECASE)
    for m in heading_pat.finditer(article):
        pt = plain_text(m.group(0))
        if is_duplicate(chapter_label, chapter_title, pt):
            new_article = article[:m.start()] + article[m.end():]
            content = content[:art_start] + new_article + content[art_close_idx:]
            path.write_text(content, encoding='utf-8')
            print(f'  [OK] Removed: {pt[:70]}')
            return True

    return False


if __name__ == '__main__':
    files = sorted(BOOK_DIR.glob('*.html'))
    print(f'Processing {len(files)} files\n')
    changed = 0
    for f in files:
        print(f'{f.name}:')
        if fix_file(f):
            changed += 1
        else:
            print(f'  [-] No duplicate found')
    print(f'\nDone. {changed}/{len(files)} files updated.')
