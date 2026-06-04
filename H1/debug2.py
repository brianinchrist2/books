import re
with open(r'D:\weiyun\3240330932\project\books\H1\基督教的兴起_ocr.md', 'r', encoding='utf-8') as f:
    lines = f.read().split('\n')

ch_line = lines[991]
print('ch_line:', repr(ch_line[:20]))

joined = ch_line
for _ in range(4):
    joined = re.sub(r'([\u4e00-\u9fa5])\s+([\u4e00-\u9fa5])', r'\1\2', joined)

print('joined:', repr(joined[:20]))
print('joined[:3]:', repr(joined[:3]))
print('joined[:3] bytes:', joined[:3].encode('utf-8'))

CHAPTER_MAP = {'第一章': '第一章 归信与基督教的增长'}
for k, v in CHAPTER_MAP.items():
    print('key:', repr(k))
    print('key bytes:', k.encode('utf-8'))
    print('startswith:', joined.startswith(k))
