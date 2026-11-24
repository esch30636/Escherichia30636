from pathlib import Path
from datetime import datetime
from shutil import copy2,copytree
import json

ROOT=Path(__file__).resolve().parent.parent
WORK=Path(__file__).resolve().parent
PROJECT=ROOT/'实验七'/'星研项目'
stamp=datetime.now().strftime('%Y%m%d-%H%M%S')
backup=Path('D:/Agent/backup')/('exp7-switch-'+stamp)
backup.mkdir(parents=True)
copy2(ROOT/'实验七'/'实验七_8086中断实验预习报告.docx',backup/'原报告.docx')
copy2(ROOT/'实验七'/'实验七_8086中断实验预习报告.docx',WORK/'switch_before.docx')
copytree(PROJECT,backup/'星研项目')
copytree(ROOT/'实验七'/'验证记录',backup/'验证记录')
old=(PROJECT/'EXP7.ASM').read_text(encoding='utf-8')
code=old.replace('FLASHES EQU 10            ; 中断期间黄灯闪10次','CTRL_WORD EQU 81H         ; PA输出，PC低4位输入')
code=code.replace('MOV AL,80H            ; 8255方式0，各口输出','MOV AL,CTRL_WORD      ; 方式0，PA输出，PC0输入')
start=code.index('IRQ_SERVICE PROC FAR')
code=code[:start]+'''IRQ_SERVICE PROC FAR
    PUSH AX               ; 保护被中断程序的寄存器
    PUSH BX
    PUSH CX
    PUSH DX
    PUSH DI
    PUSH DS
    PUSH CS
    POP DS                ; 访问正常模式灯光码
IRQ_CHECK:
    MOV DX,0272H          ; 读取8255的PC口
    IN AL,DX
    TEST AL,01H           ; PC0接拨动开关电平
    JZ IRQ_DONE           ; 拨低后恢复正常交通灯
    MOV DX,0270H
    MOV AL,0DDH           ; 仅两方向黄灯同时亮
    OUT DX,AL
    MOV BL,1
    CALL WWAIT            ; 黄灯亮一个延时单位
    MOV DX,0272H
    IN AL,DX
    TEST AL,01H           ; 每半周期再次检查开关
    JZ IRQ_DONE
    MOV DX,0270H
    MOV AL,0FFH           ; 两黄灯灭，其余灯也灭
    OUT DX,AL
    MOV BL,1
    CALL WWAIT            ; 黄灯灭一个延时单位
    JMP IRQ_CHECK         ; 开关为高则持续闪烁
IRQ_DONE:
    MOV DX,0270H
    MOV AL,CUR_LIGHT      ; 恢复中断前正常灯态
    OUT DX,AL
    POP DS                ; 按逆序恢复现场
    POP DI
    POP DX
    POP CX
    POP BX
    POP AX
    IRET                  ; 返回原断点，恢复FLAGS
IRQ_SERVICE ENDP
CODE ENDS
END START
'''
lines=code.splitlines()
(WORK/'EXP7_UTF8.ASM').write_bytes(('\r\n'.join(lines)+'\r\n').encode('utf-8'))
(WORK/'EXP7.ASM').write_bytes(('\r\n'.join(lines)+'\r\n').encode('gbk'))
(WORK/'task.json').write_text(json.dumps({'backup':str(backup),'stamp':stamp,'lines':len(lines)},ensure_ascii=False,indent=2),encoding='utf-8')
print(str(backup));print('source lines',len(lines))
