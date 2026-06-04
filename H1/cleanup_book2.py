import re

input_file = "布匿战争_final.md"
output_file = "布匿战争_cleaned.md"

with open(input_file, 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')

page_header_pattern = re.compile(r'^## 第 \d+ 页$')

processed_lines = []
skip_mode = False

for i, line in enumerate(lines):
    line_stripped = line.strip()
    
    if page_header_pattern.match(line_stripped):
        skip_mode = True
        continue
    
    if skip_mode and line_stripped == '---':
        continue
    
    if line_stripped in ['---', '']:
        continue
    
    if line_stripped.startswith('[OCR error'):
        continue
    
    if line_stripped.isdigit():
        continue
    
    skip_mode = False
    
    if line_stripped:
        processed_lines.append(line)

text_lines = []
for line in processed_lines:
    line = line.strip()
    
    if line.startswith('# '):
        text_lines.append(line)
        continue
    
    if line.startswith('* '):
        text_lines.append(line)
        continue
    
    if line.startswith('## '):
        if '序' in line or '前言' in line or '目录' in line or '第' in line and '章' in line:
            text_lines.append(line)
        continue
    
    cleaned = line
    
    text_lines.append(cleaned)

merged_lines = []
for i, line in enumerate(text_lines):
    if line.startswith('# ') or line.startswith('* ') or line.startswith('## '):
        merged_lines.append(line)
        if i + 1 < len(text_lines) and text_lines[i + 1].strip():
            merged_lines.append('')
        continue
    
    if not line.strip():
        if merged_lines and merged_lines[-1].strip():
            merged_lines.append('')
        continue
    
    merged_lines.append(line)

final = []
for line in merged_lines:
    if line.strip() or (final and final[-1].strip()):
        final.append(line)

while final and final[-1] == '':
    final.pop()

with open(output_file, 'w', encoding='utf-8') as f:
    f.write('\n'.join(final))

print(f"Done! Output saved to {output_file}")
print(f"Total lines: {len(final)}")