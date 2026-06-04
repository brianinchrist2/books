import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

BOOK_TITLE = '基督教的兴起 : 一个社会学家对历史的再思'
BOOK_TITLE_RE = re.compile(r'^' + re.escape(BOOK_TITLE) + r'\s*$')

output = []
n = len(lines)
i = 0

# Track section state
in_toc_block = False
skip_toc_block = False

while i < n:
    ln = lines[i]
    stripped = ln.strip()

    # Detect start of TOC block: lines with chapter entries like "中译序 … 1"
    # Pattern: starts with Chinese chars followed by "…" or "..." and a number
    if re.match(r'^[\u4e00-\u9fa5]+\s*[\u2026.]+\s*\d+$', stripped) or \
       re.match(r'^[\u4e00-\u9fa5]+\s*[\u2026.]+\s*\d+\s*$', stripped):
        if not skip_toc_block:
            skip_toc_block = True
            in_toc_block = True
        i += 1
        continue

    # Also detect "插 图" line followed by numbered entries
    if re.match(r'^插\s*图\s*$', stripped) or re.match(r'^插\s*图\s', stripped):
        skip_toc_block = True
        in_toc_block = True
        i += 1
        continue

    # If we're in TOC block and hit a chapter header (# 第一章 ...), end TOC block
    if in_toc_block and stripped.startswith('# ') and re.search(r'第[一二三四五六七八九十]+章', stripped):
        in_toc_block = False
        skip_toc_block = False
        # Don't skip the chapter header itself
        output.append(ln)
        i += 1
        continue

    # If we're in TOC block and hit a blank line followed by chapter header
    if in_toc_block and stripped == '':
        # Check if next non-empty line is a chapter header
        j = i + 1
        while j < n and lines[j].strip() == '':
            j += 1
        if j < n and lines[j].strip().startswith('# ') and re.search(r'第[一二三四五六七八九十]+章', lines[j].strip()):
            in_toc_block = False
            skip_toc_block = False
        i += 1
        continue

    # Skip lines that are the book title running header (alone on a line)
    if BOOK_TITLE_RE.match(stripped):
        i += 1
        continue

    # Skip lines that are just variations of the book title (too short, contain colon)
    if stripped and ':' in stripped and len(stripped) < 25 and '基督教的兴起' in stripped:
        i += 1
        continue

    # Skip corrupted chapter marker lines like "第 ~ 章 " 如信与基督教的增长"
    if re.match(r'^第\s*[~\uff5e]\s*章', stripped):
        i += 1
        continue

    # Skip lines that are ONLY a chapter marker with no other content (e.g., "第一章 归信与基督教的增长")
    # but NOT the actual # headers
    if re.match(r'^第[一二三四五六七八九十]+章\s+[^\s]', stripped) and not stripped.startswith('#'):
        i += 1
        continue

    # Clean up OCR artifacts - remove lines that are clearly garbage (contain many special chars)
    if stripped and len(stripped) < 10:
        # Check if it's just weird OCR garbage
        weird_chars = sum(1 for c in stripped if c in '`~!@#$%^&*_+=[]{}|;:<>?/\\~')
        if weird_chars > len(stripped) // 2:
            i += 1
            continue

    output.append(ln)
    i += 1

# Join and do second pass cleanup
text = ''.join(output)

# Remove multiple blank lines
text = re.sub(r'\n{3,}', '\n\n', text)

# Remove lines that are just the book title with slight variations in body
# (these are remnants from mid-paragraph splits where OCR split on colon)
lines2 = text.split('\n')
clean_lines = []
prev_was_running_header = False

for ln in lines2:
    stripped = ln.strip()
    # Skip if it's just the running header
    if BOOK_TITLE_RE.match(stripped):
        prev_was_running_header = True
        continue
    # Skip if it's a short line with the book title containing colon
    if stripped and ':' in stripped and len(stripped) < 25 and '基督教的兴起' in stripped:
        prev_was_running_header = True
        continue
    # If previous line was a running header and this is blank, skip the blank too
    if prev_was_running_header and stripped == '':
        prev_was_running_header = False
        continue
    prev_was_running_header = False
    clean_lines.append(ln)

# Remove multiple blank lines again
result = '\n'.join(clean_lines)
result = re.sub(r'\n{3,}', '\n\n', result)
result = result.strip() + '\n'

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'w', encoding='utf-8') as f:
    f.write(result)

print(f'Output: {len(clean_lines)} lines')
print(f'First 10 lines:')
for i, ln in enumerate(clean_lines[:10]):
    print(f'  {i}: {repr(ln[:60])}')