import re
with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_ocr.md', 'r', encoding='utf-8') as f:
    raw = f.read()
raw_lines = raw.split('\n')
CHAPTER_MAP = {'第一章': 'v1'}

def join_cjk(t):
    for _ in range(4):
        t = re.sub(r'([\u4e00-\u9fa5])\s+([\u4e00-\u9fa5])', r'\1\2', t)
    return t

for idx, l in enumerate(raw_lines):
    if l.strip() == '## 第 21 页':
        print('page 21 at idx', idx)
        i = idx + 1
        page_end = idx + 1
        while page_end < len(raw_lines):
            if re.match(r'^##\s*第\s*\d+\s*页\s*$', raw_lines[page_end].strip()):
                break
            page_end += 1
        print('page_end =', page_end)
        body_lines = []
        for k in range(i, page_end):
            sl = raw_lines[k].strip()
            if re.match(r'^---$', sl):
                continue
            body_lines.append(sl)
        print('body_lines count:', len(body_lines))
        if body_lines:
            print('body_lines[0]:', repr(body_lines[0][:30]))
            first = join_cjk(body_lines[0])
            print('first joined:', repr(first[:30]))
            key = '第一章'
            print('startswith:', first.startswith(key))
            print('detect:', CHAPTER_MAP.get(first[:3], None))
        break
