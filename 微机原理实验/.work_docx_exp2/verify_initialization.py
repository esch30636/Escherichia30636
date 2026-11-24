from pathlib import Path
import re,sys
sys.path.insert(0,r'D:/trash/Temp/codex-ram16-verify')
from keystone import Ks,KS_ARCH_X86,KS_MODE_16
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.x86_const import *
source=Path('.work_docx_exp2/current_code_review.asm').read_text(encoding='utf-8')
source=source[source.index('START PROC NEAR'):source.index('START ENDP')]
lines=[]
for ln in source.splitlines():
 ln=ln.split(';')[0].strip()
 if not ln or ln.startswith('ASSUME') or ' ENDP' in ln:continue
 if 'PROC NEAR' in ln:ln=ln.split()[0]+':'
 if '$' in ln:ln=ln.replace('$','TRUE' if ln.startswith('TRUE:') else 'ERROR')
 lines.append(ln)
asm='\n'.join(lines)
asm=re.sub(r'\b([0-9][0-9A-F]*)H\b',lambda m:'0x'+m.group(1),asm,flags=re.I)
asm=asm.replace('CALL Move','.byte 0xe8\n.word Move - . - 2')
asm=re.sub(r'Return:\s*RET','Return: .byte 0xc3',asm)
for n in [16,32]:
 machine=bytes(Ks(KS_ARCH_X86,KS_MODE_16).asm(asm.replace('MOV CX,0x10','MOV CX,'+str(n)))[0])
 for scenario in ['normal','source_corrupted_before_copy','target_first_corrupted','target_last_corrupted']:
  u=Uc(UC_ARCH_X86,UC_MODE_16);u.mem_map(0,0x100000);u.mem_write(0x20000,machine)
  u.reg_write(UC_X86_REG_CS,0x2000);u.reg_write(UC_X86_REG_SS,0x1000);u.reg_write(UC_X86_REG_SP,200);u.reg_write(UC_X86_REG_EFLAGS,0x402)
  for at in [0x82ffe,0x83000+2*n,0x85ffe,0x86000+2*n]:u.mem_write(at,b'\x5a\xa5')
  writes=[];init_state=[];changed=[False]
  def memhook(uc,access,address,size,value,userdata):
   if 0x83000<=address<0x83000+2*n:writes.append((address,size,value))
  def codehook(uc,address,size,userdata):
   op=bytes(uc.mem_read(address,size))
   if op==b'\xeb\xfe':uc.emu_stop();return
   if op==b'\xb9'+n.to_bytes(2,'little') and uc.reg_read(UC_X86_REG_SI)==0x3000+2*n and uc.reg_read(UC_X86_REG_CX)==0:
    init_state.append((uc.reg_read(UC_X86_REG_AX),uc.reg_read(UC_X86_REG_SI),uc.reg_read(UC_X86_REG_CX),uc.reg_read(UC_X86_REG_DS)))
    assert bytes(uc.mem_read(0x83000,2*n))==b''.join(i.to_bytes(2,'little') for i in range(n))
    if scenario=='source_corrupted_before_copy' and not changed[0]:uc.mem_write(0x83000,b'\x34\x12');changed[0]=True
   if op==b'\xf3\xa7' and scenario.startswith('target_') and not changed[0]:
    uc.mem_write(0x86000+(2*n-2 if scenario=='target_last_corrupted' else 0),b'\x34\x12');changed[0]=True
  u.hook_add(UC_HOOK_MEM_WRITE,memhook);u.hook_add(UC_HOOK_CODE,codehook)
  u.emu_start(0x20000,0x20000+len(machine),count=15000)
  assert writes==[(0x83000+2*i,2,i) for i in range(n)],writes
  assert init_state==[(n,0x3000+2*n,0,0x8000)],init_state
  for at in [0x82ffe,0x83000+2*n,0x85ffe,0x86000+2*n]:assert bytes(u.mem_read(at,2))==b'\x5a\xa5'
  success=bool(u.reg_read(UC_X86_REG_EFLAGS)&0x40)
  assert success==(not scenario.startswith('target_'))
  if scenario=='normal':
   exp=b''.join(i.to_bytes(2,'little') for i in range(n))
   assert bytes(u.mem_read(0x86000,2*n))==exp
  print(f'words={n} scenario={scenario}: initialization correct; final branch={"TRUE" if success else "ERROR"}')
  if n==16 and scenario=='normal':
   print('WRITE TRACE',', '.join(f'{a-0x80000:04X}:{v:04X}' for a,s,v in writes))
   print('END OF INITIALIZATION AX=%04X SI=%04X CX=%04X DS=%04X'%init_state[0])
print('All eight scenarios match expected behavior. Source readback corruption is copied and still passes the existing equality-only check.')
