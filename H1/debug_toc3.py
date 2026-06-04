import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

n = len(lines)
print(f"Total lines: {n}")

# Let's look for TOC-like lines with U+2026
for i in range(245, 270):
    stripped = lines[i].strip()
    has_ellipsis = '\u2026' in stripped
    if has_ellipsis:
        print(f"\nLine {i}: {repr(stripped)}")
        # Test pattern on this line
        pattern = r'^(丛书序|中译序|前言|第[一二三四五六七八九十]+章|注释|参考文献|繁表|插图)\s'
        m = re.match(pattern, stripped)
        print(f"  Pattern match: {m}")
        # What starts the line?
        print(f"  First 5 chars: {repr(stripped[:5])}")