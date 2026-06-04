import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_ocr.md', 'rb') as f:
    content = f.read()

raw_lines = content.split(b'\n')
n = len(raw_lines)
print(f"Total binary lines: {n}")

CHAPTER_PATTERNS = [
    '\u7b2c\u4e00\u7ae0',
    '\u7b2c\u4e8c\u7ae0',
    '\u7b2c\u4e09\u7ae0',
    '\u7b2c\u56db\u7ae0',
    '\u7b2c\u4e94\u7ae0',
    '\u7b2c\u516d\u7ae0',
    '\u7b2c\u4e03\u7ae0',
    '\u7b2c\u516b\u7ae0',
    '\u7b2c\u4e5d\u7ae0',
    '\u7b2c\u5341\u7ae0',
]

CHAPTER_NAMES = [
    '第一章 归信与基督教的增长',
    '第二章 早期基督教的阶层基础',
    '第三章 犹太宣教事工：为什么说可能是成功的',
    '第四章 瘟疫、社会网络与归信',
    '第五章 女性与基督教的增长',
    '第六章 帝国城市的基督教化：一个定量研究',
    '第七章 城市骚乱与危机：安提阿的个案',
    '第八章 殉道者：出自理性选择的牺牲',
    '第九章 机遇与组织',
    '第十章 关于美德的反讽',
]

FRONT_PATTERNS = [
    '\u4e1b\u4e66\u5e8f',
    '\u4e2d\u8bd1\u5e8f',
]

FRONT_NAMES = {
    '\u4e1b\u4e66\u5e8f': '\u4e1b\u4e66\u5e8f',
    '\u4e2d\u8bd1\u5e8f': '\u4e2d\u8bd1\u5e8f',
}

def jc(text):
    for _ in range(4):
        text = re.sub(r'([\u4e00-\u9fa5])\s+([\u4e00-\u9fa5])', r'\1\2', text)
    return text

def clean_line(text):
    text = jc(text)
    for c in [' ', '\u201c', '\u201d', '\r', '\n', '\u3000', '\t', '_', '\u2014', '\u2013']:
        text = text.replace(c, '')
    return text

def is_cover_line(text):
    t = text.strip()
    if not t:
        return False
    if re.search(r'ISBN\s*[\d\-]+', t):
        return True
    if re.search(r'^\s*[\d.]+\s*元\s*$', t):
        return True
    if re.search(r'定价\s*:\s*[\d.]+\s*元', t):
        return True
    if re.search(r'上海古籍出版社', t):
        return True
    if re.search(r'图书在版编目', t):
        return True
    if re.search(r'中国版本图书馆', t):
        return True
    if re.search(r'Copyright', t, re.IGNORECASE):
        return True
    if re.search(r'宗教与中国社会研究中心', t):
        return True
    if re.search(r'^[^\u4e00-\u9fa5]*[A-Za-z]{5,}[^\u4e00-\u9fa5]*$', t):
        return True
    if re.search(r'^[^\u4e00-\u9fa5]*[A-Za-z][^\u4e00-\u9fa5]*$', t) and len(t) < 40:
        return True
    if re.match(r'^\d+$', t):
        return True
    if re.match(r'^[A-Z0-9\s\-_.,:;()]+$', t) and len(t) < 60:
        return True
    if re.search(r'定价|版次|印次|开本|印张|插页|字数|印刷|装订', t) and len(t) < 60:
        return True
    if re.search(r'网址|邮箱|网址|邮政编码', t):
        return True
    if re.search(r'新华书店', t):
        return True
    return False

def next_page_start(idx):
    while idx < n:
        stripped = raw_lines[idx].strip().decode('utf-8', errors='replace')
        if re.match(r'^##\s*第\s*\d+\s*页\s*$', stripped):
            return idx
        idx += 1
    return n

def get_page_body(page_idx):
    i = page_idx + 1
    page_end = next_page_start(i)
    body = []
    for k in range(i, page_end):
        sl = raw_lines[k].strip()
        if not sl or sl == b'---':
            continue
        body.append(sl)
    return body

def page_num_of(line_idx):
    pg = line_idx
    while pg >= 0:
        t = raw_lines[pg].strip().decode('utf-8', errors='replace')
        if re.match(r'^##\s*第\s*(\d+)\s*页\s*$', t):
            m = re.match(r'^##\s*第\s*(\d+)\s*页\s*$', t)
            return int(m.group(1))
        pg -= 1
    return None

chapter_page_anchors = {}
for i in range(n):
    stripped = raw_lines[i].strip()
    stripped_text = stripped.decode('utf-8', errors='replace')
    if re.match(r'^##\s*第\s*\d+\s*页\s*$', stripped_text):
        body = get_page_body(i)
        if body:
            first_text = body[0].decode('utf-8', errors='replace').strip()
            first_clean = clean_line(first_text)
            for pat in CHAPTER_PATTERNS:
                if pat in first_clean and pat not in chapter_page_anchors:
                    chapter_page_anchors[pat] = i
            for pat in FRONT_PATTERNS:
                if pat in first_clean and pat not in chapter_page_anchors:
                    chapter_page_anchors[pat] = i

print(f"Chapter page anchors: {len(chapter_page_anchors)}")
for k in sorted(chapter_page_anchors.keys()):
    print(f"  {k!r}: line {chapter_page_anchors[k]}")

# 前言 is page 11 (line 270) — the page after 中译序 (page 10) and before TOC (page 20)
# We detect it by page number range: pages after 中译序 but before the first chapter
# BUT also verify the page actually contains 前言 content (not just cover/TOC)
if '\u524d\u8a00' not in chapter_page_anchors:
    front_anchors = [v for k, v in chapter_page_anchors.items() if k in FRONT_PATTERNS]
    chapter_anchors = [v for k, v in chapter_page_anchors.items() if k in CHAPTER_PATTERNS]
    if front_anchors and chapter_anchors:
        last_front = max(front_anchors)
        first_chapter = min(chapter_anchors)
        last_front_pg = page_num_of(last_front)
        first_chapter_pg = page_num_of(first_chapter)
        print(f"\nFront last page: {last_front_pg}, First chapter page: {first_chapter_pg}")
        if last_front_pg is not None and first_chapter_pg is not None:
            for i in range(last_front + 1, first_chapter):
                stripped = raw_lines[i].strip()
                if stripped.decode('utf-8', errors='replace').startswith('## '):
                    pg = page_num_of(i)
                    if pg is not None and last_front_pg < pg < first_chapter_pg:
                        body = get_page_body(i)
                        if body and len(body) >= 2:
                            first_text = body[0].decode('utf-8', errors='replace').strip()
                            if not first_text:
                                first_text = body[1].decode('utf-8', errors='replace').strip()
                            first_clean = clean_line(first_text)
                            if '\u4e0d\u662f' not in first_clean and '\u7b2c' not in first_clean and len(first_clean) < 40:
                                print(f"  前言 candidate: line {i}, page {pg}, first body: {first_clean[:30]!r}")
                                chapter_page_anchors['\u524d\u8a00'] = i
                                break

# Mark pages 1-6 as cover pages (actual cover/TOC/copyright pages before 丛书序)
cover_pages = set()
for i in range(n):
    stripped = raw_lines[i].strip()
    text = stripped.decode('utf-8', errors='replace')
    m = re.match(r'^##\s*第\s*(\d+)\s*页\s*$', text)
    if m:
        pg = int(m.group(1))
        if 1 <= pg <= 6:
            cover_pages.add(i)

seen_chapters = set()
output_lines = []
i = 0

while i < n:
    stripped = raw_lines[i].strip()
    stripped_text = stripped.decode('utf-8', errors='replace')

    if re.match(r'^##\s*第\s*\d+\s*页\s*$', stripped_text):
        is_chapter_page = False
        chapter_name = None

        if i in chapter_page_anchors.values():
            for pat, page in chapter_page_anchors.items():
                if page == i and pat not in seen_chapters:
                    if pat in CHAPTER_PATTERNS:
                        idx = CHAPTER_PATTERNS.index(pat)
                        chapter_name = CHAPTER_NAMES[idx]
                    else:
                        chapter_name = FRONT_NAMES.get(pat, pat)
                    seen_chapters.add(pat)
                    is_chapter_page = True
                    break

        body = get_page_body(i)

        if i in cover_pages:
            i = next_page_start(i + 1)
            if i >= n:
                break
            continue

        if is_chapter_page and chapter_name:
            if output_lines and output_lines[-1].strip():
                output_lines.append('')
            output_lines.append(f'# {chapter_name}')
            output_lines.append('')

        for bl in body:
            bl_text = bl.decode('utf-8', errors='replace').strip()
            bl_clean = clean_line(bl_text)

            if is_chapter_page:
                skip = False
                for pat in list(CHAPTER_PATTERNS) + list(FRONT_PATTERNS):
                    if pat in bl_clean and pat not in seen_chapters:
                        skip = True
                        break
                if not skip:
                    skip = False
                    for cn in CHAPTER_NAMES:
                        cn_clean = re.sub(r'[\s\u201c\u201d\uff08\uff09\u3000-\u303f\uff01-\uff1f\u2014-\u2015.,:;!?\'\"\-()（）\[\]]+', '', cn)
                        bl_for_cmp = re.sub(r'[\s\u201c\u201d\uff08\uff09\u3000-\u303f\uff01-\uff1f\u2014-\u2015.,:;!?\'\"\-()（）\[\]]+', '', bl_clean)
                        if cn_clean and cn_clean in bl_for_cmp:
                            skip = True
                            break
                    if not skip:
                        for pat in CHAPTER_PATTERNS:
                            if re.search(pat + r'[^第\s]', bl_clean):
                                skip = True
                                break
                if skip:
                    continue

            joined = jc(bl_text)
            cleaned = re.sub(r'\s{2,}', ' ', joined).strip()
            if cleaned:
                output_lines.append(cleaned)

        i = next_page_start(i + 1)
        if i >= n:
            break
        continue

    if stripped and stripped != b'---':
        text = stripped.decode('utf-8', errors='replace')
        cleaned = jc(text)
        cleaned = re.sub(r'\s{2,}', ' ', cleaned).strip()
        if cleaned:
            output_lines.append(cleaned)
    elif not stripped:
        if output_lines and output_lines[-1].strip() != '':
            output_lines.append('')

    i += 1

while output_lines and output_lines[-1].strip() == '':
    output_lines.pop()
while output_lines and output_lines[0].strip() == '':
    output_lines.pop(0)

output_lines = [ln for ln in output_lines if not is_cover_line(ln)]

final_text = '\n'.join(output_lines)
final_text = re.sub(r'\n{3,}', '\n\n', final_text)

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'w', encoding='utf-8') as f:
    f.write(final_text)

print(f'\nChapters marked ({len(seen_chapters)}):')
for c in sorted(seen_chapters):
    print(f'  - {c}')
print(f'Total lines: {len(output_lines)}')