#!/usr/bin/env python3
"""
Redesign Part-opener chapter headers.
For pages that start a new PART, show PART info prominently as dominant heading,
with CHAPTER info subordinate below it.
Also removes the article-body PART h1 (now rendered in the header).
"""
import re
import html as html_module
from pathlib import Path

BOOK_DIR = Path('D:/weiyun/3240330932/project/books/Oikos+Koinonia/d7/book')

# Files that open a new PART (part_label, chap_label, chap_title)
PART_OPENERS = [
    ('part1.html',    '第一部 解构与危机',             '第一章',   '身份的迷失'),
    ('chapter02.html','第二部 本体与根基',             '第二章',   '寻找蓝图'),
    ('chapter06.html','第三部 国度的动态扩张',         '第六章',   '救赎史的轨迹'),
    ('chapter08.html','第四部 治理与秩序：Oikonomia', '第八章',   'Oikonomia（上）'),
    ('chapter11.html','第五部 实践与生活',             '第十一章', '祭坛的转移'),
]

# CSS to inject (guarded by marker for idempotency)
CSS_MARKER = '/* Part Opener Header */'
CSS_BLOCK = """
/* Part Opener Header */
.chapter-header.part-opener {
  padding-bottom: 0;
}
.part-eyebrow {
  display: flex;
  align-items: center;
  gap: 12px;
  font-family: var(--font-ui);
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--accent);
  letter-spacing: 0.14em;
  text-transform: uppercase;
  margin-bottom: 14px;
}
.part-eyebrow::after {
  content: '';
  flex: 1;
  height: 1px;
  background: linear-gradient(to right, var(--border), transparent);
}
.part-title-main {
  font-family: var(--font-title);
  font-size: clamp(1.9rem, 4.5vw, 2.8rem);
  font-weight: 700;
  color: var(--text);
  line-height: 1.2;
  margin-bottom: 6px;
}
.part-title-sub {
  font-family: var(--font-body);
  font-size: 1.05rem;
  color: var(--muted);
  font-style: italic;
  line-height: 1.5;
  margin-bottom: 28px;
}
.part-ornament {
  text-align: center;
  color: var(--accent);
  font-size: 1rem;
  letter-spacing: 0.5em;
  margin: 16px 0 20px;
  opacity: 0.45;
  position: relative;
}
.part-ornament::before,
.part-ornament::after {
  content: '';
  position: absolute;
  top: 50%;
  width: 38%;
  height: 1px;
  background: var(--border);
}
.part-ornament::before { left: 0; }
.part-ornament::after { right: 0; }
.chapter-sub-block {
  display: flex;
  align-items: baseline;
  gap: 12px;
  flex-wrap: wrap;
}
.chapter-sub-label {
  font-family: var(--font-ui);
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--accent);
  text-transform: uppercase;
  letter-spacing: 0.1em;
  padding: 3px 9px;
  border: 1px solid currentColor;
  border-radius: 2px;
  white-space: nowrap;
}
.chapter-sub-title {
  font-family: var(--font-title);
  font-size: 1.25rem;
  color: var(--muted);
  font-style: italic;
}
@media (max-width: 768px) {
  .part-title-main { font-size: 1.6rem; }
  .part-title-sub  { font-size: 0.95rem; }
}
"""


def split_part_label(part_label):
    """Split "第二部 本体与根基" into ("第二部", "本体与根基")."""
    m = re.match(r'^(第[一二三四五六七八九十]+部)\s*[：:·]?\s*(.*)$', part_label)
    if m:
        return m.group(1), m.group(2).strip()
    return part_label, ''


def get_part_subtitle_from_article(article_html, part_name):
    """
    Extract the subtitle from the article body PART h1.
    e.g. h1="第一部 解构与危机：阻碍使命的范式错乱 CHAPTER 1", part_name="解构与危机"
    → "阻碍使命的范式错乱"
    Only returns subtitle when it adds information not already in part_name.
    """
    h1 = re.search(r'<h1[^>]*>[\s\S]*?</h1>', article_html)
    if not h1:
        return ''
    plain = re.sub(r'<[^>]+>', '', h1.group(0))
    plain = html_module.unescape(plain)
    plain = re.sub(r'CHAPTER\s*\d+', '', plain, flags=re.IGNORECASE)
    plain = re.sub(r'第[一二三四五六七八九十]+部', '', plain)
    plain = re.sub(r'\s+', ' ', plain).strip()
    # Extract part after first ：or :
    m = re.search(r'[：:](.+)$', plain)
    subtitle = m.group(1).strip() if m else ''
    # Suppress if subtitle is mostly already in part_name
    if subtitle and part_name:
        pn_norm = re.sub(r'[\s：:·\-—]', '', part_name)
        st_norm = re.sub(r'[\s：:·\-—]', '', subtitle)
        # Skip if subtitle overlaps significantly with part_name
        if pn_norm in st_norm or st_norm[:4] in pn_norm:
            return ''
    return subtitle


def build_part_opener_header(part_num, part_name, part_sub, chap_label, chap_title):
    lines = [
        f'    <div class="chapter-header part-opener">',
        f'      <div class="part-eyebrow">{part_num}</div>',
        f'      <h1 class="part-title-main">{part_name}</h1>',
    ]
    if part_sub:
        lines.append(f'      <p class="part-title-sub">{part_sub}</p>')
    lines += [
        f'      <div class="part-ornament">✦</div>',
        f'      <div class="chapter-sub-block">',
        f'        <span class="chapter-sub-label">{chap_label}</span>',
        f'        <span class="chapter-sub-title">{chap_title}</span>',
        f'      </div>',
        f'    </div>',
    ]
    return '\n'.join(lines)


def inject_css(content):
    if CSS_MARKER in content:
        return content, False
    style_close = content.rfind('</style>')
    if style_close == -1:
        return content, False
    return content[:style_close] + CSS_BLOCK + content[style_close:], True


def remove_article_part_h1(article):
    """
    Remove PART h1 (if present) and any orphaned page-break spans / CHAPTER-N
    paragraphs that appear at the very start of the article before real content.
    """
    changed = False
    # Remove PART h1
    m = re.search(r'<h1[^>]*>[\s\S]*?</h1>', article)
    if m:
        plain = html_module.unescape(re.sub(r'<[^>]+>', '', m.group(0)))
        if re.search(r'第[一二三四五六七八九十]+部', plain):
            article = article[:m.start()] + article[m.end():]
            changed = True

    # Remove orphaned page-break spans at the very start
    article = re.sub(
        r'^\s*<span[^>]*(?:page-break-before|page-break-after)[^>]*>[\s\S]*?</span>',
        '', article.lstrip(), count=1, flags=re.IGNORECASE
    )

    # Remove orphaned CHAPTER N paragraphs (italic, centered) near the start
    # Only strip up to first 500 chars of remaining content
    def strip_chapter_label(text):
        return re.sub(
            r'\s*<p[^>]*>\s*(?:<i>)?\s*(?:<span[^>]*>)?\s*CHAPTER\s*\n*\s*\d+\s*(?:</span>)?\s*(?:</i>)?\s*</p>',
            '', text, count=1, flags=re.IGNORECASE
        )

    new_article = strip_chapter_label(article[:600]) + article[600:]
    if new_article != article:
        article = new_article
        changed = True

    # Remove empty MsoNormal paragraphs at article start (up to 3)
    for _ in range(3):
        stripped = re.sub(r'^\s*<p class=MsoNormal>\s*(?:<[^>]+>)*\s*(?:</[^>]+>)*\s*</p>', '',
                          article.lstrip(), count=1)
        if stripped == article:
            break
        article = stripped
        changed = True

    return article, changed


def fix_file(fname, part_label, chap_label, chap_title):
    path = BOOK_DIR / fname
    content = path.read_text(encoding='utf-8')

    # 1. Split part label into number + name
    part_num, part_name = split_part_label(part_label)

    # 2. Get subtitle from article body h1 (before we remove it)
    art_open = re.search(r'<article[^>]*class="body-text"[^>]*>', content)
    art_close_idx = content.rfind('</article>')
    if not art_open or art_close_idx < 0:
        print(f'  [!] Cannot locate article')
        return False

    art_start = art_open.end()
    article = content[art_start:art_close_idx]
    part_sub = get_part_subtitle_from_article(article, part_name)

    # 3. Replace chapter-header div
    new_header = build_part_opener_header(part_num, part_name, part_sub, chap_label, chap_title)
    header_pattern = re.compile(
        r'<div class="chapter-header">[\s\S]*?</div>(?=\s*\n\s*<article)',
        re.DOTALL
    )
    if not header_pattern.search(content):
        # Try broader pattern
        header_pattern = re.compile(
            r'<div class="chapter-header">.*?</div>\s*(?=<article)',
            re.DOTALL
        )
    content, header_replaced = re.subn(header_pattern, new_header + '\n\n    ', content, count=1)
    if not header_replaced:
        print(f'  [!] Could not replace chapter-header')
        return False

    # 4. Remove article body PART h1
    art_open2 = re.search(r'<article[^>]*class="body-text"[^>]*>', content)
    art_close_idx2 = content.rfind('</article>')
    article2 = content[art_open2.end():art_close_idx2]
    new_article, h1_removed = remove_article_part_h1(article2)
    if h1_removed:
        content = content[:art_open2.end()] + new_article + content[art_close_idx2:]

    # 5. Inject CSS
    content, css_added = inject_css(content)

    path.write_text(content, encoding='utf-8')
    print(f'  header={"OK" if header_replaced else "SKIP"}'
          f'  body_h1={"removed" if h1_removed else "not_found"}'
          f'  css={"added" if css_added else "already_there"}')
    return True


if __name__ == '__main__':
    print(f'Fixing {len(PART_OPENERS)} Part-opener files\n')
    for fname, part_label, chap_label, chap_title in PART_OPENERS:
        print(f'{fname}:')
        fix_file(fname, part_label, chap_label, chap_title)
    print('\nDone.')
