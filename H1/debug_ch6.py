import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_ocr.md', 'rb') as f:
    raw = f.read()

raw_lines = raw.split(b'\n')
n = len(raw_lines)

def next_page_start(idx):
    while idx < n:
        stripped = raw_lines[idx].strip().decode('utf-8', errors='replace')
        if re.match(r'^##\s*第\s*\d+\s*页\s*$', stripped):
            return idx
        idx += 1
    return n

CHAPTER_PATTERNS = [
    '第一章', '第二章', '第三章', '第四章', '第五章',
    '第六章', '第七章', '第八章', '第九章', '第十章',
]

for i in range(n):
    stripped = raw_lines[i].strip().decode('utf-8', errors='replace')
    if re.match(r'^##\s*第\s*179\s*页\s*$', stripped):
        print(f'Page 179 at line {i}')
        body_start = i + 1
        body_end = next_page_start(i + 1)
        for k in range(body_start, body_end):
            sl = raw_lines[k].strip()
            if sl and sl != b'---':
                text = sl.decode('utf-8', errors='replace')
                print(f'  line {k}: {repr(text[:100])}')
        break

for i in range(n):
    stripped = raw_lines[i].strip().decode('utf-8', errors='replace')
    if re.match(r'^##\s*第\s*180\s*页\s*$', stripped):
        print(f'Page 180 at line {i}')
        body_start = i + 1
        body_end = next_page_start(i + 1)
        for k in range(body_start, body_end):
            sl = raw_lines[k].strip()
            if sl and sl != b'---':
                text = sl.decode('utf-8', errors='replace')
                print(f'  line {k}: {repr(text[:100])}')
        break