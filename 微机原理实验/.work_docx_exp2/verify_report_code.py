import sys,re
from pathlib import Path
sys.path.insert(0,r'D:/trash/Temp/codex-ram16-verify')
from keystone import Ks,KS_ARCH_X86,KS_MODE_16
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16,UC_HOOK_CODE
from unicorn.x86_const import *
s=Path('.work_docx_exp2/report_code.asm').read_text(encoding='utf-8')
s=s[s.index('START  PROC NEAR'):s.index('START  ENDP')]
lines=[]
for ln in s.splitlines():
 ln=ln.split(';')[0].strip()
 if not ln or ln.startswith('ASSUME') or ' ENDP' in ln:continue
 if 'PROC NEAR' in ln:ln=ln.split()[0]+':'
 if '$' in ln:ln=ln.replace('$','TRUE' if ln.startswith('TRUE:') else 'ERROR')
 lines.append(ln)
s='\n'.join(lines).replace('MOV AX,DATA','MOV AX,1200H')
s=re.sub(r'\b([0-9][0-9A-F]*)H\b',lambda m:'0x'+m.group(1),s,flags=re.I)
s=s.replace('CALL Move','.byte 0xe8\n.word Move - . - 2')
s=s.replace('Return:RET','Return: .byte 0xc3')
for n in [16,32]:
 code=bytes(Ks(KS_ARCH_X86,KS_MODE_16).asm(s.replace('MOV CX,0x10','MOV CX,'+str(n)))[0])
 for fault in ['none','first','last']:
  u=Uc(UC_ARCH_X86,UC_MODE_16);u.mem_map(0,0x100000);u.mem_write(0x20000,code)
  u.reg_write(UC_X86_REG_CS,0x2000);u.reg_write(UC_X86_REG_SS,0x1000);u.reg_write(UC_X86_REG_SP,200)
  for at in [0x82ffe,0x83000+2*n,0x85ffe,0x86000+2*n]:u.mem_write(at,b'\x5a\xa5')
  corrupted=[False]
  def hook(uc,at,size,data):
   op=bytes(uc.mem_read(at,size))
   if op==b'\xeb\xfe':uc.emu_stop();return
   if fault!='none' and not corrupted[0] and op==b'\xf3\xa7':
    uc.mem_write(0x86000+(2*n-2 if fault=='last' else 0),b'\x34\x12');corrupted[0]=True
  u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x20000,0x20000+len(code),count=10000)
  assert bool(u.reg_read(UC_X86_REG_EFLAGS)&0x40)==(fault=='none')
  assert u.reg_read(UC_X86_REG_SP)==200
  for at in [0x82ffe,0x83000+2*n,0x85ffe,0x86000+2*n]:assert bytes(u.mem_read(at,2))==b'\x5a\xa5'
  if fault=='none':
   expected=b''.join(i.to_bytes(2,'little') for i in range(n))
   assert bytes(u.mem_read(0x83000,2*n))==expected
   assert bytes(u.mem_read(0x86000,2*n))==expected
  print('report code',n,'words',fault,'PASS')
from hashlib import sha256
from zipfile import ZipFile
original=Path(r'D:/Legion/Downloads/实验1 数据传送 预习实验报告.docx')
assert sha256(original.read_bytes()).hexdigest()=='49ab7e68cc843d47a96430ee11abd52d3b89a776d7e5386170c773a9e2fc6237'
final=Path(r'D:/Legion/Downloads/实验2 静态存贮器16位读写 预习实验报告.docx')
with ZipFile(final) as z:
 assert z.testzip() is None
print('Final DOCX verified:',final.stat().st_size,'bytes. Original unchanged.')
