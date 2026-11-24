INT_NO EQU 2CH             ; 15+29=44(十进制)=2CH
DELAY_COUNT EQU 19576      ; 待校准为每单位0.5s
CTRL_WORD EQU 81H         ; PA输出，PC低4位输入

SSTACK SEGMENT STACK
    ORG 0400H             ; 前1KB留给中断向量表，栈从0400H开始
    DW 100 DUP(?)
STACK_TOP LABEL WORD
SSTACK ENDS

CODE SEGMENT
ASSUME CS:CODE,DS:CODE,SS:SSTACK
LIGHTS DW 06BEH,01BFH,01BEH,01BFH
       DW 01BEH,01BFH,01BEH,08BDH
       DW 06EBH,01FBH,01EBH,01FBH
       DW 01EBH,01FBH,01EBH,08DBH
LIGHTS_END LABEL WORD
CUR_LIGHT DB 0FFH          ; 保存正常模式的灯光码

START:
    CLI                   ; 初始化时禁止可屏蔽中断
    MOV AX,SSTACK
    MOV SS,AX             ; 初始化堆栈段
    MOV SP,OFFSET STACK_TOP
    PUSH CS
    POP DS                ; DS指向代码及状态表
    CLD                   ; LODSW后SI递增
    XOR AX,AX
    MOV ES,AX             ; 中断向量表位于0000段
    MOV BX,INT_NO*4       ; 类型号乘4得到表内偏移
    MOV WORD PTR ES:[BX],OFFSET IRQ_SERVICE
    MOV AX,CS
    MOV ES:[BX+2],AX      ; 低字存IP，高字存CS
    MOV DX,0273H
    MOV AL,CTRL_WORD      ; 方式0，PA输出，PC0输入
    OUT DX,AL
    MOV DX,0270H
    MOV AL,0FFH           ; 所有交通灯熄灭
    OUT DX,AL
WAIT_SWITCH_LOW:
    MOV DX,0272H          ; 开中断前等待S4回到低电平
    IN AL,DX
    TEST AL,01H
    JNZ WAIT_SWITCH_LOW
    MOV DX,0270H
    STI                   ; 初始化完成且开关为低时开中断

RESTART:
    MOV SI,OFFSET LIGHTS
NEXT_LIGHT:
    LODSW                 ; AL为灯码，AH为延时单位数
    MOV CUR_LIGHT,AL      ; 先保存将要输出的正常灯码
    OUT DX,AL             ; 更新PA口
    MOV BL,AH
    CALL WWAIT            ; 保持本状态
    CMP SI,OFFSET LIGHTS_END
    JB NEXT_LIGHT         ; 表未结束则读下一状态
    JMP RESTART           ; 循环正常交通灯

WWAIT PROC NEAR
WAIT_UNIT:
    MOV DI,5              ; 一单位含5轮内层循环
WAIT_OUTER:
    MOV CX,DELAY_COUNT
WAIT_INNER:
    LOOP WAIT_INNER
    DEC DI
    JNZ WAIT_OUTER
    DEC BL                ; 完成一个延时单位
    JNZ WAIT_UNIT
    RET
WWAIT ENDP

IRQ_SERVICE PROC FAR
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
    MOV DX,0270H  ; 恢复中断前正常灯态
    MOV AL,CUR_LIGHT    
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

