import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find lines that contain chapter markers within body text (short lines with chapter pattern)
chapter_body_lines = []
for i, ln in enumerate(lines):
    stripped = ln.strip()
    # Match things like '第一章 \" 归信与基督教的增长' or '第一章 归信与基督教的增长' or '第 ~ 章 \" 如信'
    if re.match(r'^第\s*[~\uff5e]?\s*章', stripped) and len(stripped) < 40:
        chapter_body_lines.append((i, stripped[:60]))

print(f'Found {len(chapter_body_lines)} inline chapter marker lines:')
for i, text in chapter_body_lines[:30]:
    print(f'  {i}: {text}')

# Check the TOC block
print('\nLines 253-285:')
for i in range(253, min(285, len(lines))):
    print(f'{i}: {repr(lines[i][:80])}')