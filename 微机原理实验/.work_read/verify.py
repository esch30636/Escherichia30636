import sys,re
from pathlib import Path
sys.path.insert(0,r'D:/trash/Temp/codex-ram16-verify')
from keystone import Ks,KS_ARCH_X86,KS_MODE_16
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16,UC_HOOK_CODE
from unicorn.x86_const import *
src=Path('实验二_静态RAM方案/RAM16.ASM').read_text(encoding='ascii')
body=src[src.index('START:\n'):src.index('RESULT_READY:\n')]+ 'RESULT_READY:\nHLT\n'
body=body.replace('MOV AX,_STACK','MOV AX,1000H').replace('MOV SP,OFFSET StackTop','MOV SP,0100H')
body='\n'.join(x.split(';')[0] for x in body.splitlines())
body=re.sub(r'\b([0-9][0-9A-F]*)H\b',lambda m:'0x'+m.group(1),body,flags=re.I)
for n in [16,32]:
    asm=body
    for k,v in {'RAMSEG':0x8000,'SRCOFF':0x3000,'DSTOFF':0x6000,'NWORDS':n}.items(): asm=re.sub(r'\b'+k+r'\b',hex(v),asm)
    encoded,_=Ks(KS_ARCH_X86,KS_MODE_16).asm(asm)
    code=bytes(encoded)
    for fault in ['none','source_first','destination_first','destination_last']:
        u=Uc(UC_ARCH_X86,UC_MODE_16);u.mem_map(0,0x100000)
        u.mem_write(0x20000,code);u.reg_write(UC_X86_REG_CS,0x2000)
        u.reg_write(UC_X86_REG_EFLAGS,0x402) # Start with DF=1; CLD must correct it.
        for at in [0x83000-2,0x83000+2*n,0x86000-2,0x86000+2*n]:u.mem_write(at,b'\x5a\xa5')
        done=[False]
        def hook(uc,address,size,data):
            op=bytes(uc.mem_read(address,size))
            if done[0]:return
            if fault=='source_first' and op==b'\xad':
                uc.mem_write(0x83000,b'\x34\x12');done[0]=True
            if fault.startswith('destination') and op.endswith(b'\xa7'):
                at=0x86000+(2*(n-1) if fault.endswith('last') else 0)
                uc.mem_write(at,b'\x34\x12');done[0]=True
        u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x20000,0x20000+len(code),count=20000)
        bp=u.reg_read(UC_X86_REG_BP);dx=u.reg_read(UC_X86_REG_DX);cx=u.reg_read(UC_X86_REG_CX)
        want=(1,0) if fault=='none' else (0,1 if fault=='source_first' else 2)
        assert (bp,dx)==want,(n,fault,bp,dx)
        for at in [0x83000-2,0x83000+2*n,0x86000-2,0x86000+2*n]:assert bytes(u.mem_read(at,2))==b'\x5a\xa5'
        if fault=='none':
            exp=b''.join(i.to_bytes(2,'little') for i in range(n))
            assert bytes(u.mem_read(0x83000,2*n))==exp
            assert bytes(u.mem_read(0x86000,2*n))==exp
            assert cx==0
            assert u.reg_read(UC_X86_REG_SI)==0x3000+2*n
            assert u.reg_read(UC_X86_REG_DI)==0x6000+2*n
        print(f'NWORDS={n:02X}H fault={fault:18} BP={bp} DX={dx} CX={cx:04X} PASS')
print('Machine-code checks passed; original TASM linking and real hardware not tested.')
