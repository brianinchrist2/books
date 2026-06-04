import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

BOOK_TITLE_RE = re.compile(r'^基督教的兴起\s*:\s*一个社会学家对历史的再思\s*$')

def is_garbage_line(ln):
    stripped = ln.strip()
    # Line is garbage if:
    # 1. Contains mostly non-Chinese, non-common punctuation chars
    # 2. Very short and has trailing digits (page numbers that got appended to garbage)
    if len(stripped) < 8 and re.search(r'\d+\s*$', stripped):
        # Check if it looks like garbled text
        # Count Chinese chars
        chinese = sum(1 for c in stripped if '\u4e00' <= c <= '\u9fff')
        digits = sum(1 for c in stripped if c.isdigit())
        if chinese > 0 and digits > 0 and chinese + digits == len(stripped.replace(' ', '')):
            return True
    # 2. Contains weird special chars mixed with Chinese
    if len(stripped) < 20:
        weird = sum(1 for c in stripped if c in '`~!@#$%^&*_+=[]{}|;:<>?/\\|~')
        if weird > 2:
            return True
    return False

output = []
for ln in lines:
    stripped = ln.strip()

    # Skip book title running headers
    if BOOK_TITLE_RE.match(stripped):
        continue

    # Skip short lines that are the book title with colon
    if stripped and ':' in stripped and len(stripped) < 25 and '基督教的兴起' in stripped:
        continue

    # Skip garbled lines
    if is_garbage_line(ln):
        continue

    # Skip the corrupted "第 ~ 章" line
    if re.match(r'^第\s*[~\uff5e]\s*章', stripped):
        continue

    # Skip chapter title lines in body (not headers) like "第一章 归信与基督教的增长"
    if re.match(r'^第[一二三四五六七八九十]+章\s*[\u4e00-\u9fa5]', stripped) and not stripped.startswith('#'):
        continue

    output.append(ln)

# Final cleanup: normalize blank lines
text = ''.join(output)
text = re.sub(r'\n{3,}', '\n\n', text)

result = text.strip() + '\n'

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'w', encoding='utf-8') as f:
    f.write(result)

print(f'Final lines: {len(result.splitlines())}')