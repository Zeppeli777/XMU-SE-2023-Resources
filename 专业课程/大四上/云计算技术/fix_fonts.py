# -*- coding: utf-8 -*-
"""把报告里的 macOS 字体名替换为 Windows 标配字体，修复 WPS 打开乱码。
  Songti SC（宋体-简）→ 宋体；Heiti SC（黑体-简）→ 宋体；Menlo → Consolas
直接重写 docx 包内的 document.xml / styles.xml / fontTable.xml。"""
import zipfile, shutil, re, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\86158\Desktop\cloud-compute\report_updated.docx'
TMP = SRC + '.tmp'

REPL = [
    ('Songti SC', '宋体'),
    ('Heiti SC', '宋体'),
    ('PingFang SC', '微软雅黑'),
    ('Hiragino Sans GB', '微软雅黑'),
    ('Yuanti SC', '微软雅黑'),
    ('Kaiti SC', '楷体'),
    ('Menlo', 'Consolas'),
]

# fontTable 补齐条目（最小化、带 GB2312 charset）
FONT_ENTRIES = {
    '宋体': '<w:font w:name="宋体"><w:charset w:value="86"/><w:family w:val="auto"/><w:pitch w:val="auto"/></w:font>',
    '微软雅黑': '<w:font w:name="微软雅黑"><w:charset w:value="86"/><w:family w:val="auto"/><w:pitch w:val="auto"/></w:font>',
    '楷体': '<w:font w:name="楷体"><w:charset w:value="86"/><w:family w:val="auto"/><w:pitch w:val="auto"/></w:font>',
    'Consolas': '<w:font w:name="Consolas"><w:charset w:value="0"/><w:family w:val="modern"/><w:pitch w:val="fixed"/></w:font>',
}

zin = zipfile.ZipFile(SRC)
zout = zipfile.ZipFile(TMP, 'w', zipfile.ZIP_DEFLATED)
used = set()
for item in zin.infolist():
    data = zin.read(item.filename)
    if item.filename in ('word/document.xml', 'word/styles.xml'):
        xml = data.decode('utf-8')
        for old, new in REPL:
            if old in xml:
                used.add((old, new, xml.count(old)))
                xml = xml.replace(f'"{old}"', f'"{new}"')
        data = xml.encode('utf-8')
    elif item.filename == 'word/fontTable.xml':
        xml = data.decode('utf-8')
        add = ''
        for old, new in REPL:
            if old in xml:
                used.add((old, new, xml.count(old)))
                xml = xml.replace(f'"{old}"', f'"{new}"')
        for name, entry in FONT_ENTRIES.items():
            if f'w:name="{name}"' not in xml:
                add += entry
        if add:
            xml = xml.replace('</w:fonts>', add + '</w:fonts>')
        data = xml.encode('utf-8')
    zout.writestr(item, data)
zin.close(); zout.close()
shutil.move(TMP, SRC)

print('替换记录：')
for old, new, c in sorted(used):
    print(f'  {old} → {new}（{c} 处）')
# 验证
z = zipfile.ZipFile(SRC)
leftover = []
for part in ('word/document.xml', 'word/styles.xml', 'word/fontTable.xml'):
    xml = z.read(part).decode('utf-8')
    for old, _ in REPL:
        if f'"{old}"' in xml:
            leftover.append((part, old))
print('残留 macOS 字体:', leftover if leftover else '无')
print('完成:', SRC)
