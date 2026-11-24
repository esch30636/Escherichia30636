from pathlib import Path
import sys,re
sys.path.insert(0,r'D:/trash/Temp/codex-ram16-verify')
from keystone import Ks,KS_ARCH_X86,KS_MODE_16
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16,UC_HOOK_CODE
from unicorn.x86_const import *
src=Path('实验二_静态RAM方案/RAM16.ASM').read_text(encoding='utf-8')
body=src[src.index('START   PROC NEAR'):src.index('START   ENDP')]
lines=[]
for line in body.splitlines():
    line=line.split(';')[0].strip()
    if not line or line.startswith('ASSUME') or ' ENDP' in line:continue
    if 'PROC NEAR' in line:line=line.split()[0]+':'
    if '$' in line:line=line.replace('$','TRUE' if line.startswith('TRUE:') else 'ERROR_HOLD');line=('ERROR_HOLD: '+line if not line.startswith('TRUE:') else line)
    lines.append(line)
body='\n'.join(lines)
body=body.replace('MOV AX,_STACK','MOV AX,1000H').replace('MOV AX,DATA','MOV AX,1200H')
body=re.sub(r'\b([0-9][0-9A-F]*)H\b',lambda m:'0x'+m.group(1),body,flags=re.I)
# Force the 8086 E8 rel16 / C3 encodings; Keystone's defaults use 32-bit prefixes.
body=body.replace('CALL Move','.byte 0xe8\n.word Move - . - 2')
body=re.sub(r'(?m)^RET$', '.byte 0xc3',body)
ks=Ks(KS_ARCH_X86,KS_MODE_16)
for n in [16,32]:
 code=bytes(ks.asm(body.replace('NWORDS',str(n)))[0])
 for fault in ['none','source_first','destination_first','destination_last']:
  u=Uc(UC_ARCH_X86,UC_MODE_16);u.mem_map(0,0x100000);u.mem_write(0x20000,code)
  u.reg_write(UC_X86_REG_CS,0x2000);u.reg_write(UC_X86_REG_EFLAGS,0x402)
  for at in [0x82ffe,0x83000+n*2,0x85ffe,0x86000+n*2]:u.mem_write(at,b'\x5a\xa5')
  hit=[False];copydirection=[]
  def hook(uc,at,size,data):
   op=bytes(uc.mem_read(at,size))
   if op==b'\xeb\xfe':uc.emu_stop();return
   if op==b'\xf3\xa5':copydirection.append(bool(uc.reg_read(UC_X86_REG_EFLAGS)&0x400))
   if hit[0]:return
   if fault=='source_first' and op==b'\x39\x04':uc.mem_write(0x83000,b'\x34\x12');hit[0]=True
   if fault.startswith('destination') and op==b'\xf3\xa7':
    p=0x86000+(2*(n-1) if fault.endswith('last') else 0);uc.mem_write(p,b'\x34\x12');hit[0]=True
  u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x20000,0x20000+len(code),count=20000)
  result=(u.reg_read(UC_X86_REG_BP),u.reg_read(UC_X86_REG_DX))
  assert result==((1,0) if fault=='none' else (0,1 if fault=='source_first' else 2)),(n,fault,result)
  for at in [0x82ffe,0x83000+n*2,0x85ffe,0x86000+n*2]:assert bytes(u.mem_read(at,2))==b'\x5a\xa5'
  if fault=='none':
   exp=b''.join(i.to_bytes(2,'little') for i in range(n));assert bytes(u.mem_read(0x83000,n*2))==exp;assert bytes(u.mem_read(0x86000,n*2))==exp
   assert copydirection and all(copydirection)
   assert u.reg_read(UC_X86_REG_SP)==200
  assert not(u.reg_read(UC_X86_REG_EFLAGS)&0x400)
  print(f'main n={n:02X}H fault={fault} result={result}: PASS')
move=body[body.index('Move:'):]
for si,di,n in [(0x3000,0x3002,8),(0x3002,0x3000,8),(0x3000,0x6000,8),(0x6000,0x3000,8),(0x3000,0x3000,8),(0x3000,0x6000,0)]:
 entry=f'mov ax,0x1000\nmov ss,ax\nmov sp,200\nmov ax,0x8000\nmov ds,ax\nmov es,ax\nmov si,{si}\nmov di,{di}\nmov cx,{n}\n.byte 0xe8\n.word Move - . - 2\nhlt\n'
 code=bytes(ks.asm(entry+move)[0]);u=Uc(UC_ARCH_X86,UC_MODE_16);u.mem_map(0,0x100000);u.mem_write(0x20000,code);u.reg_write(UC_X86_REG_CS,0x2000);u.reg_write(UC_X86_REG_EFLAGS,0x402)
 start=0x82f00;buf=bytes((i*37+11)%256 for i in range(0x3300));u.mem_write(start,buf)
 expected=bytearray(buf);s=0x80000+si-start;d=0x80000+di-start;expected[d:d+2*n]=buf[s:s+2*n]
 u.emu_start(0x20000,0x20000+len(code),count=20000)
 assert bytes(u.mem_read(start,len(buf)))==bytes(expected),(si,di,n)
 assert u.reg_read(UC_X86_REG_SP)==200
 assert not(u.reg_read(UC_X86_REG_EFLAGS)&0x400)
 print(f'Move si={si:04X} di={di:04X} words={n}: PASS')
print('14 scenarios passed; original TASM/TLINK and physical hardware not tested.')
