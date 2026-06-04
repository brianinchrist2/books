import re

CHAPTER_NAMES = [
    '第一章 归信与基督教的增长',
    '第二章 早期基督教的阶层基础',
    '第三章 犹太宣教事工：为什么说可能是成功的',
    '第四章 瘟疫、社会网络与归信',
    '第五章 女性与基督教的增长',
    '第六章 帝国城市的基督教化：一个定量研究',
    '第七章 城市骚乱与危机：安提阿的个案',
    '第八章 殉道者：出自理性选择的牺牲',
    '第九章 机遇与组织',
    '第十章 关于美德的反讽',
]

cn = CHAPTER_NAMES[5]
cn_clean = re.sub(r'[\s\u201c\u201d\uff08\uff09\u3000-\u303f\uff01-\uff0f\u2014-\u2015.,:;!?\'\"\-()（）\[\]]+', '', cn)
print('cn_clean:', repr(cn_clean))
print('Bytes:', [hex(ord(c)) for c in cn_clean])
print('ff1a in range?:', '0xff1a' in [hex(ord(c)) for c in cn_clean])

# Test the problematic line
bl_clean = '第六章 " 帝国城市的基督教化 : 一个定量研究'
bl_for_cmp = re.sub(r'[\s\u201c\u201d\uff08\uff09\u3000-\u303f\uff01-\uff0f\u2014-\u2015.,:;!?\'\"\-()（）\[\]]+', '', bl_clean)
print()
print('bl_clean:', repr(bl_clean))
print('bl_for_cmp:', repr(bl_for_cmp))
print('Match?:', cn_clean in bl_for_cmp)