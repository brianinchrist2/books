import re

with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_整理.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Analyze the TOC area
print("Lines 248-270 character analysis:")
for i in range(248, min(270, len(lines))):
    ln = lines[i].rstrip('\n')
    print(f"\n{i}: {repr(ln)}")
    # Check for ellipsis-like characters
    for j, c in enumerate(ln):
        if ord(c) > 0x2000:  # Show unusual Unicode
            print(f"  char {j}: U+{ord(c):04X} '{c}'")