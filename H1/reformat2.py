import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

n = len(lines)

# Find TOC block: starts with page number entries like "... 1" and ends before "# 第一章"
# Pattern: look for line matching "第X章 ... N" or "中译序 ... N" etc.
# and the block ends at "# 第一章"

# Strategy: scan through, detect TOC start (chapter numeral + ellipsis + number)
# and TOC end (blank line before # 第一章)

BOOK_TITLE_RE = re.compile(r'^基督教的兴起\s*:\s*一个社会学家对历史的再思\s*$')

toc_start = None
toc_end = None

i = 0
while i < n:
    stripped = lines[i].strip()

    # TOC entry pattern: starts with Chinese, has ellipsis, ends with number
    # e.g. "中译序 … 1" or "第一章 归信与基督教的增长 … 1"
    # We detect if a line has: Chinese chars, then U+2026, then digits at end
    has_ellipsis = '\u2026' in stripped or '...' in stripped

    # Check if line is a TOC entry (chapter/section name + ellipsis + page number)
    is_toc_entry = False
    if has_ellipsis:
        # Check if it ends with a page number
        if re.search(r'\d+\s*$', stripped):
            # Check if it starts with a known section name pattern
            if re.match(r'^(丛书序|中译序|前言|第[一二三四五六七八九十]+章|注释|参考文献|繁表|插图)\s', stripped):
                is_toc_entry = True

    if is_toc_entry and toc_start is None:
        toc_start = i
    elif is_toc_entry and toc_start is not None:
        pass  # continue in TOC block
    elif not is_toc_entry and toc_start is not None:
        # Check if we're at end of TOC block
        # TOC block ends with blank line before "# 第一章"
        if stripped == '':
            # Check if next lines have # 第一章
            j = i + 1
            while j < n and lines[j].strip() == '':
                j += 1
            if j < n and lines[j].strip().startswith('# 第一章'):
                toc_end = i  # end before this blank line
                break
    i += 1

print(f"TOC block: lines {toc_start} to {toc_end}")
if toc_start and toc_end:
    for k in range(toc_start, min(toc_end + 2, n)):
        print(f"  {k}: {repr(lines[k][:80])}")

# Now rewrite: remove lines [toc_start, toc_end) - the TOC block
output_lines = []
for i in range(n):
    if toc_start is not None and toc_end is not None:
        if toc_start <= i < toc_end:
            continue  # skip TOC block
    output_lines.append(lines[i])

# Now do cleanup pass
text = ''.join(output_lines)

# Remove multiple blank lines
text = re.sub(r'\n{3,}', '\n\n', text)

# Split and clean
clean = []
prev_was_header = False
for ln in text.split('\n'):
    stripped = ln.strip()

    # Skip book title running header (alone on a line)
    if BOOK_TITLE_RE.match(stripped):
        prev_was_header = True
        continue

    # Skip short lines that are just the book title (with colon)
    if stripped and ':' in stripped and len(stripped) < 25 and '基督教的兴起' in stripped:
        prev_was_header = True
        continue

    # Skip the corrupted "第 ~ 章" line
    if re.match(r'^第\s*[~\uff5e]\s*章', stripped):
        continue

    # Skip lines that are chapter titles in body (e.g., "第一章 归信与基督教的增长" as body text)
    if re.match(r'^第[一二三四五六七八九十]+章\s+[^\s]', stripped) and not stripped.startswith('#'):
        continue

    # If previous was a running header and this is blank, skip the blank
    if prev_was_header and stripped == '':
        prev_was_header = False
        continue

    prev_was_header = False
    clean.append(ln)

result = '\n'.join(clean)
result = re.sub(r'\n{3,}', '\n\n', result)
result = result.strip() + '\n'

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'w', encoding='utf-8') as f:
    f.write(result)

print(f'\nFinal: {len(clean)} lines')