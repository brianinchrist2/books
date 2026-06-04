import re

input_file = "布匿战争_final.md"
output_file = "布匿战争_整理.md"

with open(input_file, 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')
result_lines = []
skip_next = False
page_header_pattern = re.compile(r'^## 第 \d+ 页$')

i = 0
while i < len(lines):
    line = lines[i].strip()
    
    if page_header_pattern.match(line):
        i += 1
        skip_next = True
        continue
    
    if skip_next and line == '---':
        i += 1
        continue
    skip_next = False
    
    if line == '':
        if result_lines and result_lines[-1] != '':
            result_lines.append('')
    else:
        result_lines.append(line)
    
    i += 1

cleaned_lines = []
i = 0
while i < len(result_lines):
    line = result_lines[i]
    
    if line.startswith('# '):
        cleaned_lines.append(line)
        cleaned_lines.append('')
        i += 1
        continue
    
    if line.startswith('* '):
        cleaned_lines.append(line)
        i += 1
        continue
    
    if line.startswith('## '):
        cleaned_lines.append(line)
        cleaned_lines.append('')
        i += 1
        continue
    
    if line.isdigit() and i + 1 < len(result_lines):
        next_line = result_lines[i + 1]
        if next_line == '' or next_line.isdigit():
            i += 1
            continue
    
    cleaned_lines.append(line)
    i += 1

final_lines = []
prev_empty = False
for line in cleaned_lines:
    if line == '':
        if not prev_empty:
            final_lines.append(line)
        prev_empty = True
    else:
        final_lines.append(line)
        prev_empty = False

while final_lines and final_lines[-1] == '':
    final_lines.pop()
while final_lines and final_lines[-1] == '':
    final_lines.pop()

with open(output_file, 'w', encoding='utf-8') as f:
    f.write('\n'.join(final_lines))

print(f"Done! Output saved to {output_file}")
print(f"Total lines: {len(final_lines)}")