import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_ocr.md', 'rb') as f:
    content = f.read()
raw_lines = content.split(b'\n')
n = len(raw_lines)

def jc(t):
    for _ in range(4):
        t = re.sub(r'([\u4e00-\u9fa5])\s+([\u4e00-\u9fa5])', r'\1\2', t)
    return t

def clean_line(text):
    text = jc(text)
    for c in [' ', '\u201c', '\u201d', '\r', '\n', '\u3000', '\t', '_', '\u2014', '\u2013']:
        text = text.replace(c, '')
    return text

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

CHAPTER_PATTERNS = ['\u7b2c\u4e00\u7ae0', '\u7b2c\u4e8c\u7ae0', '\u7b2c\u4e09\u7ae0', '\u7b2c\u56db\u7ae0', '\u7b2c\u4e94\u7ae0', '\u7b2c\u516d\u7ae0', '\u7b2c\u4e03\u7ae0', '\u7b2c\u516b\u7ae0', '\u7b2c\u4e5d\u7ae0', '\u7b2c\u5341\u7ae0']
FRONT_PATTERNS = ['\u4e1b\u4e66\u5e8f', '\u4e2d\u8bd1\u5e8f', '\u524d\u8a00']

i = 244
stripped = raw_lines[i].strip()
body = get_page_body(i)
first_text = body[0].decode('utf-8', errors='replace').strip()
first_clean = clean_line(first_text)

print(f'first_clean = {repr(first_clean)}')
print(f'first_clean bytes: {first_clean.encode("utf-8").hex()}')
print()
for pat in FRONT_PATTERNS:
    result = pat in first_clean
    eq = pat == first_clean
    print(f'{repr(pat)}: in={result} eq={eq} pat_bytes={pat.encode("utf-8").hex()}')
