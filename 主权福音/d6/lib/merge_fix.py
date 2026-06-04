import os

files = [
    r'D:\weiyun\3240330932\project\books\主权福音\d6\lib\写作大纲与计划.md',
    r'D:\weiyun\3240330932\project\books\主权福音\d6\lib\主权福音 一1-zh-CN.md',
    r'D:\weiyun\3240330932\project\books\主权福音\d6\lib\主权福音 二-zh-CN.md',
    r'D:\weiyun\3240330932\project\books\主权福音\d6\lib\传福音策略 一-zh-CN.md',
    r'D:\weiyun\3240330932\project\books\主权福音\d6\lib\传福音的策略四-zh-CN.md',
    r'D:\weiyun\3240330932\project\books\主权福音\d6\lib\传福音的策略 五-zh-CN.md'
]

output_file = r'D:\weiyun\3240330932\project\books\主权福音\d6\lib\主权福音与传福音_完整合订稿.md'

with open(output_file, 'w', encoding='utf-8-sig') as outfile:
    for fpath in files:
        if not os.path.exists(fpath):
            print(f'Warning: File not found: {fpath}')
            continue
            
        content = ''
        # 尝试使用 UTF-8 读取
        try:
            with open(fpath, 'r', encoding='utf-8') as infile:
                content = infile.read()
        except UnicodeDecodeError:
            # 如果失败，尝试使用 GBK 读取
            try:
                with open(fpath, 'r', encoding='gbk') as infile:
                    content = infile.read()
            except Exception as e:
                print(f'Error reading {fpath}: {e}')
                continue
        
        outfile.write(content)
        outfile.write('\n\n---\n\n') # 在文件间添加分隔符
        print(f'Successfully merged: {os.path.basename(fpath)}')

print(f'\nAll done! Saved to: {output_file}')
