; 实验三采用规则A和16位读写，LED低电平点亮
; 开关变化后先流水，再显示该次开关状态
IO_PORT EQU 0230H             ; CS5对应的偶地址端口

_STACK SEGMENT STACK
        DW 100 DUP(?)         ; 给CALL和PUSH留出堆栈
_STACK ENDS

DATA SEGMENT
LAST_SW DW 0                  ; 上次已经处理的16位开关值
DATA ENDS

CODE SEGMENT
        ASSUME CS:CODE,DS:DATA,SS:_STACK
START:
        MOV AX,_STACK         ; 先设置堆栈，保证子程序能返回
        MOV SS,AX             ; SS指向堆栈段
        MOV SP,200            ; 100个字共200字节
        MOV AX,DATA           ; 取变量所在的段地址
        MOV DS,AX             ; DS指向数据段
        MOV DX,IO_PORT        ; 读244、写273都用这个端口
        IN AX,DX              ; 一次读出两片244的16位数据
        MOV LAST_SW,AX        ; 保存上电时的开关状态
        OUT DX,AX             ; 上电先让灯显示当前开关状态

WAIT_CHANGE:
        IN AX,DX              ; 不断查看现在的开关状态
        CMP AX,LAST_SW        ; 和上次处理过的状态比较
        JE WAIT_CHANGE        ; 没变化就保持原来的灯光
        PUSH AX               ; 暂存这一次读到的新状态
        CALL DEBOUNCE         ; 稍等一下，避开触点抖动
        POP BX                ; BX取回刚才的新状态
        IN AX,DX              ; 再读一次，确认开关已经稳定
        CMP AX,BX             ; 两次读数应当相同
        JNE WAIT_CHANGE       ; 仍在变化就重新等稳定状态
        MOV LAST_SW,AX        ; 记住本次需要显示的状态
        CALL RUN_LIGHT        ; 依次点亮16盏灯
        MOV AX,LAST_SW        ; 流水结束后取回开关状态
        OUT DX,AX             ; 显示开关控制的灯光并保持
        JMP WAIT_CHANGE       ; 等下一次开关变化

RUN_LIGHT PROC NEAR
        PUSH AX               ; 流水灯不改坏调用前的AX
        PUSH CX               ; 保存调用前的循环次数
        MOV AX,0FFFEH         ; 只有第0位为0，先亮第一盏灯
        MOV CX,16             ; 一共点亮16个位置
LIGHT_NEXT:
        OUT DX,AX             ; 把这一拍的灯光送到两片273
        CALL DELAY100         ; 让当前这盏灯保持一小段时间
        ROL AX,1              ; 把唯一的0移到下一位
        LOOP LIGHT_NEXT       ; 16个位置显示完才返回
        POP CX                ; 恢复原来的循环次数
        POP AX                ; 恢复原来的AX
        RET                   ; 返回主程序
RUN_LIGHT ENDP

DEBOUNCE PROC NEAR
        PUSH CX               ; 不影响主程序使用CX
        MOV CX,4700           ; 按4MHz估算约等待20ms
DB_WAIT:
        LOOP DB_WAIT          ; 用短循环等待开关稳定
        POP CX                ; 恢复CX
        RET                   ; 返回主程序
DEBOUNCE ENDP

DELAY100 PROC NEAR
        PUSH CX               ; 延时前保存循环计数
        PUSH DX               ; 保存调用者的端口地址
        MOV DX,100            ; 外层循环100次
D100_OUT:
        MOV CX,235            ; 每轮内层循环235次
D100_IN:
        LOOP D100_IN          ; CX减到0才结束内层循环
        DEC DX                ; 外层次数减1
        JNZ D100_OUT          ; 没数完就继续
        POP DX                ; 恢复原来的端口地址
        POP CX                ; 恢复原来的循环计数
        RET                   ; 按4MHz估算约延时100ms
DELAY100 ENDP

CODE ENDS
        END START             ; 程序从START开始
