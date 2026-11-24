from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from lxml import etree as E
from hashlib import sha256
import json
T=Path(r'D:/Legion/Downloads/微机原理资料包/.work_docx_exp2')
S=T/'before_32_words.docx';O=T/'report_contiguous_bytes.docx'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';q=lambda t:'{'+W+'}'+t
with ZipFile(S) as z:parts={i.filename:z.read(i.filename) for i in z.infolist()}
root=E.fromstring(parts['word/document.xml']);body=root.find(q('body'))
def text(p):return ''.join(p.xpath('.//w:t/text()',namespaces={'w':W}))
def ptext(p,t):
 r=p.find(q('r'));props=deepcopy(r.find(q('rPr'))) if r is not None and r.find(q('rPr')) is not None else None
 for c in list(p):
  if c.tag!=q('pPr'):p.remove(c)
 r=E.SubElement(p,q('r'))
 if props is not None:r.append(props)
 tt=E.SubElement(r,q('t'));tt.text=t;tt.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 return p
def getcode():
 out=[];inside=False
 for p in body.findall(q('p')):
  t=text(p)
  if t.startswith('; 实验二：'):inside=True
  if inside:out.append(t)
  if inside and t.strip().startswith('END START'):break
 return out
oldcode=getcode()
mapping={
'2、按字对源区':'2、按字写入，使3000H～301FH的32个字节依次为00H～1FH，再按字复制到6000H～601FH，用REPE CMPSW校验；DS=ES=8000H。',
'本实验按3000H':'本实验每次写16位，共写16个字（32字节），三处CX均为10H。Byte窗口应连续显示00H～1FH；按字显示则为0100H、0302H直至1F1EH。',
'; 本版处理16个字：':'; 按16位写入32个连续字节：00H～1FH，CX=10H。',
'; 若需写入0000H～001FH':'; 初值AX=0100H，每写一个字后加0202H。',
'; 此时源区扩展到':'; 源区3000H～301FH，目标区6000H～601FH，共16个字。'}
for p in body.findall(q('p')):
 t=text(p)
 for start,new in mapping.items():
  if t.startswith(start):ptext(p,new);break
 else:
  if t.strip().startswith('MOV AX,0000H'):
   ptext(p,'       MOV AX,0100H           ; AH=01H、AL=00H，先写00 01')
  elif t.strip().startswith('INC AX'):
   ptext(p,'       ADD AX,0202H           ; 高、低字节各加2，下一字写02 03')
  elif t.startswith('本实验在实验一Move框架上完成了'):
   ptext(p,'程序沿用实验一Move框架，以16位字操作实现连续字节00H～1FH的写入、复制和校验。两片62256分别承担低、高字节通道，系统A1接RAM A0；段地址8000H使源、目标落在B4的存储器片选范围内。')
  elif t.startswith('将字节操作改为字操作时'):
   ptext(p,'为得到Byte视图中的连续字节，初值取0100H，每次增加0202H，使低、高字节分别保存相邻的偶数和奇数。复制计数仍为16个字；倒序末字起点按“起点＋2×字数－2”计算。')
children=list(body);ri=next(i for i,p in enumerate(children) if p.tag==q('p') and text(p)=='实验结果');si=next(i for i,p in enumerate(children) if p.tag==q('p') and text(p)=='实验总结')
proto=deepcopy(children[ri+1]);heading=children[si]
for p in children[ri+1:si]:body.remove(p)
results=[
'指令级仿真通过：源区3000H～301FH的32个字节依次为00H～1FH，按字复制后，目标区6000H～601FH与源区一致。新初始化方案的硬件结果仍需按同一序列复核。',
'Byte窗口应显示00 01 02 03…1E 1F。按字查看时，首字为0100H，末字为1F1EH；最后的1FH是301FH处的字节，复制后位于601FH。',
'倒序复制从301EH、601EH的末字开始。比较前重置SI、DI、CX并执行CLD；全部比较完成时SI=3020H、DI=6020H、CX=0。',
'源、目标相同只能证明复制一致；初值是否正确，还应逐字节核对00H～1FH。比较结果依据ZF及TRUE/ERROR位置判断，不能只看CX。']
at=body.index(heading)
for t in results:body.insert(at,ptext(deepcopy(proto),t));at+=1
newcode=getcode()
def ins(lines):return [s for t in lines if (s:=t.split(';')[0].strip())]
oldins=ins(oldcode);newins=ins(newcode)
assert len(oldins)==len(newins)
diff=[(a,b) for a,b in zip(oldins,newins) if a!=b]
assert diff==[('MOV AX,0000H','MOV AX,0100H'),('INC AX','ADD AX,0202H')],diff
assert sum(x=='MOV CX,10H' for x in newins)==3
alltext='\n'.join(text(p) for p in body.findall(q('p')))
for obsolete in ['0000H～000FH','0000H～001FH','3000H～303FH','6000H～603FH','MOV CX,20H']:
 assert obsolete not in alltext,obsolete
assert not root.findall('.//'+q('tbl'))
parts['word/document.xml']=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
parts['word/media/image3.png']=(T/'flow_sequential_bytes.png').read_bytes()
with ZipFile(O,'w',ZIP_DEFLATED) as z:
 for n,data in parts.items():z.writestr(n,data)
with ZipFile(S) as old,ZipFile(O) as new:
 assert set(old.namelist())==set(new.namelist())
 for n in old.namelist():
  if n not in ['word/document.xml','word/media/image3.png']:assert old.read(n)==new.read(n),n
(T/'report_contiguous_bytes_code.asm').write_text('\n'.join(newcode)+'\n',encoding='utf-8')
(T/'report_contiguous_manifest.json').write_text(json.dumps({'source_sha256':sha256(S.read_bytes()).hexdigest(),'output':str(O),'user_correction':'Byte display should be 00 01 02 03 ... 1F','initial_AX':'0100H','step_AX':'0202H','count':'16 words = 32 bytes','source':'3000H-301FH','target':'6000H-601FH','hardware_status':'not confirmed for revised initialization'},ensure_ascii=False,indent=2),encoding='utf-8')
print(O)
print('Only two executable instructions changed from the original; all three counts remain 10H; no tables.')

