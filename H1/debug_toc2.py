import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

n = len(lines)
print(f"Total lines: {n}")

# Let's look for TOC-like lines with U+2026
for i in range(245, 270):
    stripped = lines[i].strip()
    has_ellipsis = '\u2026' in stripped
    has_dots = '...' in stripped
    if has_ellipsis or has_dots:
        print(f"Line {i}: has_ellipsis={has_ellipsis}, has_dots={has_dots}")
        print(f"  Content: {repr(stripped)}")

# Test regex patterns
print("\nTesting regex on line 251:")
ln = lines[251].strip()
print(f"Line: {repr(ln)}")
print(f"Has U+2026: {chr(0x2026) in ln}")

# Check if matches TOC pattern
pattern = r'^(丛书序|中译序|前言|第[一二三四五六七八九十]+章|注释|参考文献|繁表|插图)\s'
print(f"Matches TOC start pattern: {bool(re.match(pattern, ln))}")
print(f"Ends with number: {bool(re.search(r'\d+\s*$', ln))}")