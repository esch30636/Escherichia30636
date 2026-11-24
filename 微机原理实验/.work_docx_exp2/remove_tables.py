from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from hashlib import sha256
from lxml import etree as E
import json
T=Path(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2')
S=T/'before_remove_tables.docx';O=T/'report_no_tables_review.docx'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q=lambda x:'{'+W+'}'+x
with ZipFile(S) as z:parts={i.filename:z.read(i.filename) for i in z.infolist()}
r=E.fromstring(parts['word/document.xml']);b=r.find(q('body'))
def text(e):return ''.join(e.itertext()) if False else ''.join(e.xpath('.//w:t/text()',namespaces={'w':W}))
paragraphs=b.findall(q('p'))
normal=deepcopy(next(p for p in paragraphs if text(p).startswith('断电后接线')))
codeproto=deepcopy(next(p for p in paragraphs if text(p).startswith('_STACK SEGMENT')))
def ptext(p,t):
    for c in list(p):
        if c.tag!=q('pPr'):p.remove(c)
    rr=E.SubElement(p,q('r'))
    rp=E.SubElement(rr,q('rPr'))
    rf=E.SubElement(rp,q('rFonts'));rf.set(q('ascii'),'Times New Roman');rf.set(q('hAnsi'),'Times New Roman');rf.set(q('eastAsia'),'宋体')
    sz=E.SubElement(rp,q('sz'));sz.set(q('val'),'24')
    clr=E.SubElement(rp,q('color'));clr.set(q('val'),'000000')
    tt=E.SubElement(rr,q('t'));tt.text=t;tt.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    return p
def newpara(t):return ptext(deepcopy(normal),t)
def newcode(t):
    p=deepcopy(codeproto)
    runs=p.findall(q('r'))
    rpr=deepcopy(runs[0].find(q('rPr'))) if runs and runs[0].find(q('rPr')) is not None else E.Element(q('rPr'))
    for c in list(p):
        if c.tag!=q('pPr'):p.remove(c)
    rr=E.SubElement(p,q('r'));rr.append(rpr)
    tt=E.SubElement(rr,q('t'));tt.text=t or ' ';tt.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    return p
tables=b.findall(q('tbl'));assert len(tables)==4
replacements=[
['BLE、BHE均为低电平时选中两片RAM；仅BLE低时选低字节片，仅BHE低时选高字节片；两者均高时均不选中。'],
['B4 RAM区的CS、BLE、BHE分别接A3区的mCS0、BLE、BHE，RD、WR分别接MEMR、MEMW。',
 '地址线：B4 JP49（A0～A7）接A3 JP29（A1～A8）；B4 JP38（A8～A15）接A3 JP33（A9～A16）。',
 '数据线：B4 JP57（D0～D7）接A3 JP42，B4 JP56（D8～D15）接A3 JP40，均按同名数据线连接。'],
['D3区的CS、A0、A1分别接A3区的CS1、A0、A1；D3显示接口B、C分别接F5的B、C。'],
['进入Move时SI=3000H、DI=6000H、CX=10H；倒序复制后SI=2FFEH、DI=5FFEH、CX=0。全部比较相等时SI=3020H、DI=6020H、CX=0、ZF=1，停在TRUE；不等时停在ERROR。']]
for tb,ss in zip(tables,replacements):
    at=b.index(tb)
    for t in ss:b.insert(at,newpara(t));at+=1
    following=tb.getnext()
    b.remove(tb)
    if following is not None and following.tag==q('p') and not text(following).strip() and not following.findall('.//'+q('drawing')) and not following.findall('.//'+q('br')):b.remove(following)
edits=[
('字数说明：','字数说明：3000H～301FH共32字节，可放16个字，程序取CX=10H，写入0000H～000FH。若写0000H～001FH，三处CX改为20H，源、目标末地址扩展到303FH、603FH。'),
('地址逐根按','RAM地址线按Ai接系统A(i+1)，核对排线起点和顺序。RAM A15是板端标识，单片62256实际地址输入为A0～A14。'),
('D3的B、C为','D3的B、C是显示驱动接口，不能用PB、PC排针替代。选做显示需配套显示库，基础程序使用TRUE/ERROR判断。'),
('沿用实验一的段结构','程序沿用Move及TRUE/ERROR结构，按字赋值、复制和比较；SS、SP由装载调试环境初始化。'),
('Move中CX的单位','Move按字数计算末字起点：起点＋2×CX－2。本例从301EH、601EH倒序复制，返回后主程序用CLD恢复正向比较。'),
('以下为预期现象','以下为预期现象，实测数据和截图待实验后补充。'),
('按字显示时','源区3000H～301FH按字依次为0000H～000FH；复制后目标区6000H～601FH应与源区一致。'),
('调试计划：','调试时观察8000:3000与8000:6000。复制完成后暂停，改坏目标首字或末字，再继续比较，检查ERROR分支。'),
('最后一个字不等时','末字错误时CX也可能为0，应根据ZF和JNE判断。'),
('实际记录：','实测数据、截图和运行现象：实验后补充。'),
('预习思考：','Move比较SI和DI，是为了在同段区域重叠时选择复制方向。本实验两区不重叠，保留原方向判断，正向或倒序复制均可。')]
for p in list(b.findall(q('p'))):
    t=text(p)
    for start,new in edits:
        if t.startswith(start):ptext(p,new);break
    if t.startswith('与实验一相比，三处CX') or t.startswith('本实验将软件数据传送扩展到'):b.remove(p)
# Keep user's cover, source headings, images and page geometry intact.
# Replace only the code block with the exact last code2 content written to F.
code=(T/'latest_F_code2.txt').read_text(encoding='utf-8').strip('\r\n')
before,after=code.split('\nMove PROC NEAR',1)
mainlines=before.splitlines();movelines=('Move PROC NEAR'+after).splitlines()
children=list(b)
start=next(i for i,p in enumerate(children) if p.tag==q('p') and text(p).startswith('_STACK SEGMENT'))
end=next(i for i,p in enumerate(children) if p.tag==q('p') and text(p).startswith('Move按字数计算末字起点'))
for x in children[start:end]:b.remove(x)
at=start
def insert(x):
    global at
    b.insert(at,x);at+=1
for ln in mainlines:insert(newcode(ln))
br=E.Element(q('p'));rr=E.SubElement(br,q('r'));bb=E.SubElement(rr,q('br'));bb.set(q('type'),'page');insert(br)
continuation=newpara('实验源代码 续')
for rr in continuation.findall(q('r')):
    rp=rr.find(q('rPr'));E.SubElement(rp,q('b'))
insert(continuation)
for ln in movelines:
    if ln.strip():insert(newcode(ln))
for p in list(b.findall(q('p'))):
    if text(p).startswith('Move按字数计算末字起点'):b.remove(p)
# Let the compact result paragraphs follow the shorter code continuation.
for p in b.findall(q('p')):
    if text(p)=='实验结果':
        pp=p.find(q('pPr'))
        if pp is not None:
            for x in pp.findall(q('pageBreakBefore')):pp.remove(x)
parts['word/document.xml']=E.tostring(r,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(O,'w',ZIP_DEFLATED) as z:
    for n,data in parts.items():z.writestr(n,data)
with ZipFile(S) as old,ZipFile(O) as new:
    assert set(old.namelist())==set(new.namelist())
    for n in old.namelist():
        if n!='word/document.xml':assert old.read(n)==new.read(n),n
    for n in new.namelist():
        if n.endswith('.xml'):
            try:xml=E.fromstring(new.read(n))
            except E.XMLSyntaxError:continue
            assert not xml.findall('.//'+q('tbl')),'Table remains in '+n
# Compare code exactly, excluding the visual continuation label/page-break.
texts=[text(p) for p in b.findall(q('p'))]
a=next(i for i,t in enumerate(texts) if t=='; 实验二：静态存贮器16位读写实验，沿用code1.txt的结构')
e=next(i for i,t in enumerate(texts[a:],a) if t.strip().startswith('END START'))
got='\n'.join(t if t.strip() else '' for t in texts[a:e+1] if t!='实验源代码 续')
want='\n'.join(t for t in code.splitlines())
assert [t.rstrip() for t in got.splitlines() if t.strip()]==[t.rstrip() for t in want.splitlines() if t.strip()]
oldroot=E.fromstring(ZipFile(S).read('word/document.xml'));oldbody=oldroot.find(q('body'))
for oldp,newp in zip(list(oldbody)[:19],list(b)[:19]):assert E.tostring(oldp)==E.tostring(newp)
(T/'edit_no_tables_manifest.json').write_text(json.dumps({'source_sha256':sha256(S.read_bytes()).hexdigest(),'tables_removed':4,'code_source':'Last saved F:/code2.asm, retained conversation copy; F drive currently unavailable','output':str(O)},ensure_ascii=False,indent=2),encoding='utf-8')
print(O)
print('Removed 4 tables; all other ZIP parts and cover preserved; report code matches code2.')

