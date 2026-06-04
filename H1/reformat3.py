import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

n = len(lines)

# Find TOC block
# TOC entries: start with chapter marker, have ellipsis (U+2026), end with page number
# The OCR removed spaces after chapter numbers, so pattern must handle that

BOOK_TITLE_RE = re.compile(r'^基督教的兴起\s*:\s*一个社会学家对历史的再思\s*$')

# Pattern to detect a TOC entry line
# Starts with chapter/section name, has ellipsis, ends with number
def is_toc_entry(ln):
    stripped = ln.strip()
    if '\u2026' not in stripped and '...' not in stripped:
        return False
    if not re.search(r'\d+\s*$', stripped):
        return False
    # Match start patterns (without requiring space after chapter number since OCR removed it)
    patterns = [
        r'^丛书序',
        r'^中译序',
        r'^前言',
        r'^第[一二三四五六七八九十]+章',  # chapter marker, no space needed after
        r'^注释',
        r'^参考文献',
        r'^繁表',
        r'^插图',
    ]
    for p in patterns:
        if re.match(p, stripped):
            return True
    return False

toc_start = None
toc_end = None

i = 0
while i < n:
    stripped = lines[i].strip()

    if is_toc_entry(stripped):
        if toc_start is None:
            toc_start = i
    elif toc_start is not None:
        # We've exited TOC entries
        # Check if this is the blank line before # 第一章
        if stripped == '':
            # Check if next non-blank is # 第一章
            j = i + 1
            while j < n and lines[j].strip() == '':
                j += 1
            if j < n and re.match(r'^#\s*第[一二三四五六七八九十]+章', lines[j].strip()):
                toc_end = i
                break
        elif re.match(r'^#\s*第[一二三四五六七八九十]+章', stripped):
            # The TOC block ends right before this chapter header
            toc_end = i
            break
    i += 1

print(f"TOC block: lines {toc_start} to {toc_end}")
if toc_start is not None and toc_end is not None:
    for k in range(toc_start, min(toc_end + 2, n)):
        print(f"  {k}: {repr(lines[k][:80])}")

# Build output skipping TOC block
output_lines = []
for i in range(n):
    if toc_start is not None and toc_end is not None:
        if toc_start <= i < toc_end:
            continue
    output_lines.append(lines[i])

# Clean up
text = ''.join(output_lines)
text = re.sub(r'\n{3,}', '\n\n', text)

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

    # Skip lines that are chapter titles in body (no # prefix, just "第一章 xxx")
    if re.match(r'^第[一二三四五六七八九十]+章\s*[\u4e00-\u9fa5]', stripped) and not stripped.startswith('#'):
        continue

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