; 实验四使用8255控制交通灯，所有LED低电平点亮
; PA0/1/2为南北红/黄/绿，PA4/5/6为东西红/黄/绿
PA_PORT     EQU 0270H          ; 8255的PA口
CTRL_PORT   EQU 0273H          ; 8255的控制口
GREEN_TICKS EQU 50             ; 绿灯保持50个约100ms单位
YELLOW_TICKS EQU 5             ; 黄灯每次亮、灭各约0.5秒
FLASH_COUNT EQU 3             ; 每次切换前黄灯闪3次
RED_TICKS   EQU 10             ; 全红保持约1秒

_STACK SEGMENT STACK
        DW 100 DUP(?)         ; 给子程序和寄存器压栈留空间
_STACK ENDS

DATA SEGMENT
DATA ENDS

CODE SEGMENT
        ASSUME CS:CODE,DS:DATA,SS:_STACK
START:
        MOV AX,_STACK         ; 初始化堆栈段
        MOV SS,AX             ; SS指向堆栈
        MOV SP,200            ; 栈顶设在200字节处
        MOV AX,DATA           ; 取数据段地址
        MOV DS,AX             ; 完成数据段初始化
        MOV DX,CTRL_PORT      ; 选择8255控制口
        MOV AL,80H            ; 方式0，PA、PB、PC全部输出
        OUT DX,AL             ; 把工作方式写入8255
        MOV AL,0EEH           ; 南北、东西两个红灯都亮
        CALL SHOW             ; 初始化后立即输出全红
        MOV BX,RED_TICKS       ; 上电全红约1秒
        CALL HOLD_LIGHT       ; 保持全红，随后进入循环

MAIN_LOOP:
        MOV AL,0EBH           ; 南北绿、东西红，其他灯灭
        CALL SHOW             ; 输出这一阶段的灯光
        MOV BX,GREEN_TICKS     ; 南北通行约5秒
        CALL HOLD_LIGHT       ; 在这段时间内保持不变
        MOV AL,0EDH           ; 南北黄、东西红
        MOV AH,0EFH           ; 南北黄灭，东西红继续亮
        CALL BLINK_YELLOW     ; 南北黄灯亮灭3次
        MOV AL,0EEH           ; 切换方向前先让双方全红
        CALL SHOW             ; 输出全红
        MOV BX,RED_TICKS       ; 全红约1秒
        CALL HOLD_LIGHT       ; 保持这一阶段
        MOV AL,0BEH           ; 东西绿、南北红，其他灯灭
        CALL SHOW             ; 换为东西方向通行
        MOV BX,GREEN_TICKS     ; 东西通行约5秒
        CALL HOLD_LIGHT       ; 保持绿灯
        MOV AL,0DEH           ; 东西黄、南北红
        MOV AH,0FEH           ; 东西黄灭，南北红继续亮
        CALL BLINK_YELLOW     ; 东西黄灯亮灭3次
        MOV AL,0EEH           ; 再次进入双方全红
        CALL SHOW             ; 输出全红
        MOV BX,RED_TICKS       ; 全红约1秒
        CALL HOLD_LIGHT       ; 保持后重新放行南北方向
        JMP MAIN_LOOP         ; 交通灯按上述次序一直循环

SHOW PROC NEAR
        PUSH DX               ; 先保存调用者的DX
        MOV DX,PA_PORT        ; 选择接LED的PA口
        OUT DX,AL             ; 把AL中的灯光码送到PA口
        POP DX                ; 恢复DX
        RET                   ; 返回调用位置
SHOW ENDP

HOLD_LIGHT PROC NEAR
        PUSH BX               ; BX传入要保持的时间单位数
HOLD_NEXT:
        CALL DELAY100         ; 每次等待约100ms
        DEC BX                ; 剩余时间单位减1
        JNZ HOLD_NEXT         ; 没到设定时间就继续等
        POP BX                ; 恢复原来的BX
        RET                   ; 灯光码在等待期间不会改变
HOLD_LIGHT ENDP

BLINK_YELLOW PROC NEAR
        PUSH AX               ; AL是黄灯亮码，AH是黄灯灭码
        PUSH BX               ; 保存原来的时间参数
        PUSH SI               ; 保存原来的循环计数
        MOV SI,FLASH_COUNT     ; 设置黄灯闪烁次数
BLINK_NEXT:
        CALL SHOW             ; 先输出AL，让黄灯点亮
        MOV BX,YELLOW_TICKS    ; 亮约0.5秒
        CALL HOLD_LIGHT       ; 保持黄灯亮
        XCHG AL,AH            ; 把黄灯灭码换到AL
        CALL SHOW             ; 黄灯熄灭，对向红灯仍亮
        MOV BX,YELLOW_TICKS    ; 灭约0.5秒
        CALL HOLD_LIGHT       ; 保持黄灯灭
        XCHG AL,AH            ; 换回黄灯亮码，准备下一次
        DEC SI                ; 闪烁次数减1
        JNZ BLINK_NEXT        ; 没闪够3次就继续
        POP SI                ; 恢复SI
        POP BX                ; 恢复BX
        POP AX                ; 恢复AL、AH
        RET                   ; 返回主程序，进入全红阶段
BLINK_YELLOW ENDP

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
