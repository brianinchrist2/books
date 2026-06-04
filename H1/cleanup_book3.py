import re

input_file = "布匿战争_final.md"
output_file = "布匿战争_完全整理.md"

with open(input_file, 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')

page_header_pattern = re.compile(r'^## 第 \d+ 页$')

clean_lines = []
skip_page_header = False

for line in lines:
    stripped = line.strip()
    
    if page_header_pattern.match(stripped):
        skip_page_header = True
        continue
    
    if skip_page_header and stripped in ['---', '']:
        continue
    
    if stripped.startswith('[OCR error'):
        continue
    
    if stripped.isdigit():
        continue
    
    skip_page_header = False
    
    if stripped:
        clean_lines.append(stripped)

book_start = 0
for i, line in enumerate(clean_lines):
    if '布匿战争：罗马、迦太基与地中海霸权的争夺' in line:
        book_start = i
        break

if book_start > 0:
    clean_lines = clean_lines[book_start:]

result = []

for i, line in enumerate(clean_lines):
    if line.startswith('# '):
        result.append(line)
        result.append('')
        continue
    
    if line.startswith('* '):
        result.append(line)
        continue
    
    if '章' in line and ('第' in line or '序' in line or '前 言' in line or '目 录' in line):
        if not line.startswith('## '):
            line = '## ' + line
        result.append(line)
        result.append('')
        continue
    
    if not line.strip():
        if result and result[-1].strip():
            result.append('')
        continue
    
    result.append(line)

while result and result[-1] == '':
    result.pop()

with open(output_file, 'w', encoding='utf-8') as f:
    f.write('\n'.join(result))

print(f"Done! Output saved to {output_file}")
print(f"Total lines: {len(result)}")