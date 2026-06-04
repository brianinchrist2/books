#!/usr/bin/env python3
"""
Replace the Part Opener Header CSS block in the 5 part-opener HTML files
with a refined "Ancient Manuscript — Refined Monumentality" design.
"""
from pathlib import Path

BOOK_DIR = Path('D:/weiyun/3240330932/project/books/Oikos+Koinonia/d7/book')
FILES = ['part1.html', 'chapter02.html', 'chapter06.html', 'chapter08.html', 'chapter11.html']

MARKER = '/* Part Opener Header */'
SENTINEL = '/* --- refined-monumentality-v2 --- */'

NEW_CSS = f"""/* Part Opener Header */
{SENTINEL}

/* ── 1. Wrapper ── */
.chapter-header.part-opener {{
  padding-bottom: 0;
  overflow: visible;
}}

/* ── 2. Folio-marker eyebrow ── */
.part-eyebrow {{
  position: relative;
  display: flex;
  align-items: center;
  gap: 0;
  margin-bottom: 20px;
}}
.part-eyebrow::before {{
  content: '◆';
  font-size: 0.55rem;
  color: var(--accent);
  margin-right: 8px;
  flex-shrink: 0;
  opacity: 0.7;
}}
.part-eyebrow::after {{
  content: '';
  flex: 1;
  height: 1px;
  background: linear-gradient(to right, var(--border) 60%, transparent);
  margin-left: 10px;
}}
.part-eyebrow span,
.part-eyebrow {{
  font-family: var(--font-ui);
  font-size: 0.7rem;
  font-weight: 700;
  color: var(--accent);
  letter-spacing: 0.18em;
  text-transform: uppercase;
}}

/* ── 3. Monumental Part Title ── */
.part-title-main {{
  font-family: var(--font-title);
  font-size: clamp(2rem, 5.5vw, 3.1rem);
  font-weight: 700;
  color: var(--text);
  line-height: 1.15;
  letter-spacing: 0.06em;
  margin-bottom: 0;
  text-shadow: 0 1px 0 rgba(139,58,27,0.08);
  position: relative;
  padding-bottom: 18px;
}}
/* Signature stroke under title */
.part-title-main::after {{
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  width: 52px;
  height: 2px;
  background: var(--accent);
  border-radius: 1px;
}}

/* ── 4. Optional subtitle ── */
.part-title-sub {{
  font-family: var(--font-body);
  font-size: 0.97rem;
  color: var(--muted);
  font-style: italic;
  line-height: 1.55;
  margin-top: 10px;
  margin-bottom: 0;
  max-width: 38em;
}}

/* ── 5. Architectural ornament divider ── */
.part-ornament {{
  display: flex;
  align-items: center;
  gap: 0;
  margin: 26px 0 22px;
  color: var(--accent);
  font-size: 0.75rem;
  opacity: 0.5;
}}
.part-ornament::before,
.part-ornament::after {{
  content: '';
  flex: 1;
  max-width: 120px;
  height: 1px;
}}
.part-ornament::before {{
  background: linear-gradient(to right, transparent, var(--border));
  margin-right: 12px;
}}
.part-ornament::after {{
  background: linear-gradient(to left, transparent, var(--border));
  margin-left: 12px;
}}

/* ── 6. Chapter caption block ── */
.chapter-sub-block {{
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding-left: 14px;
  border-left: 2.5px solid var(--accent);
  margin-top: 2px;
}}
.chapter-sub-label {{
  font-family: var(--font-ui);
  font-size: 0.65rem;
  font-weight: 700;
  color: var(--accent);
  letter-spacing: 0.16em;
  text-transform: uppercase;
  border: none;
  padding: 0;
  border-radius: 0;
  white-space: nowrap;
}}
.chapter-sub-title {{
  font-family: var(--font-title);
  font-size: 1.2rem;
  font-style: italic;
  font-weight: 400;
  color: var(--text);
  letter-spacing: 0.02em;
}}

@media (max-width: 768px) {{
  .part-title-main  {{ font-size: 1.75rem; letter-spacing: 0.04em; }}
  .part-ornament    {{ margin: 20px 0 16px; }}
  .part-ornament::before, .part-ornament::after {{ max-width: 80px; }}
  .chapter-sub-title {{ font-size: 1.05rem; }}
}}
"""


def fix_file(path: Path) -> bool:
    content = path.read_text(encoding='utf-8')

    # Skip if already patched with this version
    if SENTINEL in content:
        print(f'  [skip] already patched')
        return False

    marker_pos = content.find(MARKER)
    if marker_pos == -1:
        print(f'  [skip] marker not found')
        return False

    style_close = content.find('</style>', marker_pos)
    if style_close == -1:
        print(f'  [skip] </style> not found after marker')
        return False

    content = content[:marker_pos] + NEW_CSS + '\n' + content[style_close:]
    path.write_text(content, encoding='utf-8')
    return True


if __name__ == '__main__':
    print(f'Updating Part Opener CSS in {len(FILES)} files\n')
    changed = 0
    for fname in FILES:
        path = BOOK_DIR / fname
        print(f'{fname}:')
        if fix_file(path):
            changed += 1
            print(f'  [OK] CSS replaced')
    print(f'\nDone. {changed}/{len(FILES)} files updated.')
