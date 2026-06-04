#!/usr/bin/env python3
"""Convert Oikos+Koinonia book HTML files to Markdown."""

import re
import os
import html

BOOK_DIR = r'D:\weiyun\3240330932\project\books\Oikos+Koinonia\d7\book'
OUTPUT_DIR = os.path.join(BOOK_DIR, 'md')

FILES = [
    'preface.html', 'preface_interactive.html', 'keywords.html',
    'introduction.html', 'part1.html',
    'chapter02.html', 'chapter03.html', 'chapter04.html', 'chapter05.html',
    'chapter06.html', 'chapter07.html', 'chapter08.html', 'chapter09.html',
    'chapter10.html', 'chapter11.html', 'chapter12.html', 'chapter13.html',
    'chapter14.html', 'chapter15.html',
    'conclusion.html', 'appendix.html', 'guide.html', 'index.html',
]


def extract_text_from_para(para_text: str) -> str:
    """Extract clean text from a <p> block that contains <span> children."""
    # Collapse whitespace/newlines across the HTML (spans split across lines)
    para_text = re.sub(r'>\s+<', '><', para_text)
    para_text = para_text.replace('\n', ' ').replace('\r', ' ')

    # Remove <a> footnote anchors
    para_text = re.sub(r'<a[^>]*name="[^"]*"[^>]*></a>', '', para_text)
    para_text = re.sub(
        r'<a[^>]*href="#_ftnref[^"]*"[^>]*><span[^>]*></span></a>',
        '', para_text
    )

    # Process spans: extract text, handle <b>, <i> inside
    spans = re.findall(r'<span[^>]*>(.*?)</span>', para_text, re.DOTALL)

    if not spans:
        # Fallback: just strip tags
        text = re.sub(r'<[^>]+>', '', para_text)
        text = html.unescape(text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    parts = []
    for span in spans:
        # Handle bold
        span = re.sub(r'<b>\s*(.*?)\s*</b>', r' **\1** ', span)
        # Handle italic
        span = re.sub(r'<i>\s*(.*?)\s*</i>', r' *\1* ', span)
        # Handle <br>
        span = span.replace('<br>', ' ').replace('<br/>', ' ')
        # Remove any remaining tags
        span = re.sub(r'<[^>]+>', '', span)
        span = html.unescape(span)
        parts.append(span)

    text = ''.join(parts)

    # Clean up whitespace
    text = re.sub(r'[ \t]+', ' ', text)
    # Remove spaces before CJK/fullwidth punctuation
    text = re.sub(r' ([，。、；：？！\.,;:!?\)】」』》）])', r'\1', text)
    # Remove spaces after CJK/fullwidth punctuation
    text = re.sub(r'([（【「『「\(]) ', r'\1', text)

    # Clean up bold/italic markers with adjacent spaces
    text = re.sub(r'\*\*\s+', '**', text)
    text = re.sub(r'\s+\*\*', '**', text)
    text = re.sub(r'\*\s+', '*', text)
    text = re.sub(r'\s+\*', '*', text)

    return text.strip()


def extract_title(filepath: str) -> str:
    """Extract page title from <title> tag."""
    with open(filepath, 'r', encoding='utf-8') as f:
        c = f.read()
    m = re.search(r'<title>(.*?)</title>', c)
    if m:
        return m.group(1).strip()
    return ''


def clean_title(title: str) -> str:
    """Clean title by removing book name prefix/suffix."""
    t = title
    # Remove book-name prefix
    for prefix in ['家教会的本体论革命 — ', '家教会的本体论革命—', '家教会的本体论革命']:
        if t.startswith(prefix):
            t = t[len(prefix):]
    # Remove book-name suffix
    for suffix in [' — 家教会的本体论革命', '—家教会的本体论革命']:
        if t.endswith(suffix):
            t = t[:-len(suffix)]
    t = t.strip(' \u2014\u2013-\t')
    return t


def extract_article_html(filepath: str) -> str:
    """Extract the article/main content block from HTML."""
    with open(filepath, 'r', encoding='utf-8') as f:
        c = f.read()

    # Remove <script> blocks
    c = re.sub(r'<script[^>]*>.*?</script>', '', c, flags=re.DOTALL)
    # Remove <nav class="sidebar">
    c = re.sub(r'<nav[^>]*class="sidebar"[^>]*>.*?</nav>', '', c, flags=re.DOTALL)
    # Remove topbar / progress / overlay / reading-info / back-btn etc
    c = re.sub(
        r'<div[^>]*id="(topbar|progress-bar|progress-wrap|reading-info|back-btn|section-nav)"[^>]*>.*?</div>',
        '', c, flags=re.DOTALL
    )
    c = re.sub(r'<div[^>]*class="overlay"[^>]*>.*?</div>', '', c, flags=re.DOTALL)
    # Remove concept panel aside
    c = re.sub(r'<aside[^>]*class="concept-panel"[^>]*>.*?</aside>', '', c, flags=re.DOTALL)
    # Remove footer
    c = re.sub(r'<footer[^>]*>.*?</footer>', '', c, flags=re.DOTALL)
    # Remove style blocks
    c = re.sub(r'<style[^>]*>.*?</style>', '', c, flags=re.DOTALL)

    # Extract article
    art = re.search(r'<article[^>]*>(.*?)</article>', c, re.DOTALL)
    if art:
        return art.group(1)

    # Fallback: extract main
    main = re.search(r'<main[^>]*>(.*?)</main>', c, re.DOTALL)
    if main:
        return main.group(1)

    return ''


def extract_cover_content(filepath: str) -> str:
    """Extract cover/TOC page content for index.html."""
    with open(filepath, 'r', encoding='utf-8') as f:
        c = f.read()

    c = re.sub(r'<script[^>]*>.*?</script>', '', c, flags=re.DOTALL)

    title = ''
    subtitle = ''
    tagline = ''

    m = re.search(r'<h1[^>]*class="cover-main-title"[^>]*>(.*?)</h1>', c, re.DOTALL)
    if m:
        title = m.group(1).strip()

    m = re.search(r'class="cover-sub-title"[^>]*>(.*?)</div>', c, re.DOTALL)
    if m:
        subtitle = m.group(1).strip()
        subtitle = html.unescape(subtitle)
        subtitle = subtitle.replace('&middot;', '\u00b7')

    m = re.search(r'class="cover-tagline"[^>]*>(.*?)</p>', c, re.DOTALL)
    if m:
        tagline = m.group(1).strip()

    # Extract part-level TOC
    toc_parts = re.split(r'<div class="cover-part-title">', c)
    toc_lines = []
    for part_block in toc_parts[1:]:
        part_title_end = part_block.find('</div>')
        part_title = part_block[:part_title_end].strip()
        items = re.findall(
            r'<a[^>]*class="cover-toc-item"[^>]*>.*?<span class="item-title">(.*?)</span>',
            part_block, re.DOTALL
        )
        toc_lines.append((part_title, items))

    lines = []
    lines.append(f'# {title}')
    lines.append('')
    lines.append(f'**{subtitle}**')
    lines.append('')
    lines.append(f'*{tagline}*')
    lines.append('')
    lines.append('---')
    lines.append('')
    lines.append('## 目录')
    lines.append('')
    for part_title, items in toc_lines:
        lines.append(f'### {part_title}')
        lines.append('')
        for item in items:
            lines.append(f'- {item}')
        lines.append('')

    return '\n'.join(lines)


def heading_level(tag: str) -> int:
    m = re.match(r'h(\d)', tag)
    if m:
        return int(m.group(1))
    return 0


def convert_para_to_md(para_html: str) -> str:
    text = extract_text_from_para(para_html)
    if not text:
        return ''
    return text + '\n\n'


def convert_heading_to_md(tag: str, heading_html: str) -> str:
    level = heading_level(tag)
    text = extract_text_from_para(heading_html)
    if not text:
        return ''
    prefix = '#' * level
    return f'{prefix} {text}\n\n'


def process_article(article_html: str) -> str:
    """Convert article HTML to full markdown."""
    lines = []
    pattern = r'(<(?:h[34]|p|div|section|blockquote)[^>]*>.*?</(?:h[34]|p|div|section|blockquote)>)'
    blocks = re.findall(pattern, article_html, re.DOTALL)

    for block in blocks:
        tag_match = re.match(r'<(h[34])', block)
        if tag_match:
            md = convert_heading_to_md(tag_match.group(1), block)
            if md:
                lines.append(md)
            continue

        if block.startswith('<p'):
            md = convert_para_to_md(block)
            if md:
                lines.append(md)
            continue

        if block.startswith('<div') and ('footnote' in block.lower()):
            fn_items = re.findall(r'<p[^>]*>(.*?)</p>', block, re.DOTALL)
            for fn in fn_items:
                fn_id_match = re.search(r'<a[^>]*name="_ftn(\d+)"', fn)
                fn_text = extract_text_from_para(fn)
                if fn_text:
                    fn_num = fn_id_match.group(1) if fn_id_match else ''
                    lines.append(f'[^{fn_num}]: {fn_text}\n\n')

    result = ''.join(lines)
    result = re.sub(r'\n{4,}', '\n\n\n', result)
    return result.strip()


def convert_file(html_name: str, output_dir: str):
    """Convert a single HTML file to MD."""
    html_path = os.path.join(BOOK_DIR, html_name)
    md_name = html_name.replace('.html', '.md')
    md_path = os.path.join(output_dir, md_name)

    if html_name == 'index.html':
        md_content = extract_cover_content(html_path)
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        print(f'  {html_name} -> {md_name}  (COVER, {len(md_content)} chars)')
        return

    title = extract_title(html_path)
    article = extract_article_html(html_path)

    if not article:
        print(f'  WARNING: No article content found in {html_name}')
        return

    md_content = process_article(article)

    if title:
        title_clean = clean_title(title)
        if title_clean:
            first_line = md_content.split('\n')[0] if md_content else ''
            if first_line.startswith('# '):
                pass  # content already has heading
            else:
                md_content = f'# {title_clean}\n\n{md_content}'

    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(md_content)

    print(f'  {html_name} -> {md_name}  ({len(md_content)} chars)')


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f'Converting {len(FILES)} files...\n')

    for fname in FILES:
        fpath = os.path.join(BOOK_DIR, fname)
        if not os.path.exists(fpath):
            print(f'  SKIP: {fname} not found')
            continue
        convert_file(fname, OUTPUT_DIR)

    print(f'\nDone. Output directory: {OUTPUT_DIR}')
    print(f'\nFiles created:')
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if f.endswith('.md'):
            fpath = os.path.join(OUTPUT_DIR, f)
            size = os.path.getsize(fpath)
            print(f'  {f:35s} {size:>6} bytes')


if __name__ == '__main__':
    main()
