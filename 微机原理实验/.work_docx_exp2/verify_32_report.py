from pathlib import Path
import sys,re
sys.path.insert(0,r'D:/trash/Temp/codex-ram16-verify')
from keystone import Ks,KS_ARCH_X86,KS_MODE_16
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.x86_const import *
s=Path('.work_docx_exp2/report_32_code.asm').read_text(encoding='utf-8')
s=s[s.index('START PROC NEAR'):s.index('START ENDP')]
a=[]
for line in s.splitlines():
 line=line.split(';')[0].strip()
 if not line or line.startswith('ASSUME') or ' ENDP' in line:continue
 if 'PROC NEAR' in line:line=line.split()[0]+':'
 if '$' in line:line=line.replace('$','TRUE' if line.startswith('TRUE:') else 'ERROR')
 a.append(line)
s='\n'.join(a)
s=re.sub(r'\b([0-9][0-9A-F]*)H\b',lambda m:'0x'+m.group(1),s,flags=re.I)
s=s.replace('CALL Move','.byte 0xe8\n.word Move - . - 2');s=re.sub(r'Return:\s*RET','Return: .byte 0xc3',s)
code=bytes(Ks(KS_ARCH_X86,KS_MODE_16).asm(s)[0])
for fault in ['none','first','last']:
 u=Uc(UC_ARCH_X86,UC_MODE_16);u.mem_map(0,0x100000);u.mem_write(0x20000,code)
 u.reg_write(UC_X86_REG_CS,0x2000);u.reg_write(UC_X86_REG_SS,0x1000);u.reg_write(UC_X86_REG_SP,200);u.reg_write(UC_X86_REG_EFLAGS,0x402)
 guards=[0x82ffe,0x83040,0x85ffe,0x86040]
 for at in guards:u.mem_write(at,b'\x5a\xa5')
 writes=[];changed=[False]
 def mem(uc,access,at,size,value,data):
  if 0x83000<=at<=0x8303f:writes.append((at,size,value))
 def step(uc,at,size,data):
  op=bytes(uc.mem_read(at,size))
  if op==b'\xeb\xfe':uc.emu_stop();return
  if fault!='none' and not changed[0] and op==b'\xf3\xa7':
   uc.mem_write(0x86000+(62 if fault=='last' else 0),b'\x34\x12');changed[0]=True
 u.hook_add(UC_HOOK_CODE,step);u.hook_add(UC_HOOK_MEM_WRITE,mem)
 u.emu_start(0x20000,0x20000+len(code),count=15000)
 assert writes==[(0x83000+2*i,2,i) for i in range(32)]
 assert bool(u.reg_read(UC_X86_REG_EFLAGS)&0x40)==(fault=='none')
 for at in guards:assert bytes(u.mem_read(at,2))==b'\x5a\xa5'
 if fault=='none':
  expected=b''.join(i.to_bytes(2,'little') for i in range(32))
  assert bytes(u.mem_read(0x83000,64))==expected and bytes(u.mem_read(0x86000,64))==expected
  assert u.reg_read(UC_X86_REG_SI)==0x3040 and u.reg_read(UC_X86_REG_DI)==0x6040
  print('Last source word:',bytes(u.mem_read(0x8303e,2)).hex(' '),'last target word:',bytes(u.mem_read(0x8603e,2)).hex(' '))
 print('32-word simulation:',fault,'PASS')
