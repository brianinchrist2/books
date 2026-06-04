import re

s = '第六章 帝国城市的基督教化：一个定量研究'
result = re.sub(r'[\s\u201c\u201d\uff08\uff09\u3000-\u303f\uff01-\uff0f\u2014-\u2015.,:;!?\'\"\-()（）\[\]]+', '', s)
print('Result:', repr(result))
print('Has fullwidth colon?:', '\uff1a' in result)
print('Bytes:', [hex(ord(c)) for c in result])