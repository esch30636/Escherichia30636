; 实验二：基于实验一 Move 框架的 16 位 SRAM 读写程序
; NWORDS=10H：16个字，3000H~301FH，字值0000H~000FH。
; 若要求完整写入0000H~001FH，将NWORDS改为20H，范围扩展到303FH/603FH。

NWORDS  EQU 10H               ; 定义处理的字数，而非字节数

_STACK  SEGMENT STACK         ; 定义堆栈段
        DW 100 DUP(?)        ; 分配100个字，即200字节
_STACK  ENDS

DATA    SEGMENT               ; 保留实验一的数据段结构
DATA    ENDS

CODE    SEGMENT               ; 定义代码段

START   PROC NEAR             ; 主程序，保留实验一的过程结构
        ASSUME CS:CODE, DS:DATA, SS:_STACK

        MOV AX,_STACK        ; 将堆栈段地址送AX
        MOV SS,AX            ; 设置堆栈段，下一条立即设置SP
        MOV SP,200           ; 栈顶偏移200，十进制，等于100个字的大小

        MOV AX,DATA          ; 保留实验一的数据段初始化
        MOV DS,AX            ; 初始化DS
        MOV ES,AX            ; 初始化ES
        NOP                  ; 保留实验一的空操作

        MOV AX,8000H         ; 外部RAM窗口从物理80000H开始
        MOV DS,AX            ; 源数据实际位于B4外接RAM
        MOV ES,AX            ; 目标数据也位于B4外接RAM
        CLD                  ; 清除方向标志，默认地址递增
        XOR BP,BP            ; BP初始为0，全部通过后才改为1

        MOV CX,NWORDS        ; 初始化NWORDS个字
        MOV SI,3000H         ; 源区起始偏移
        XOR AX,AX            ; 首个字值为0000H
WRITE_DATA:
        MOV [SI],AX          ; 写一个16位字，低字节在低地址
        ADD SI,2             ; 下一个字的地址增加2
        INC AX               ; 下一个字的数值增加1
        LOOP WRITE_DATA      ; 逐字完成源区赋值

        MOV CX,NWORDS        ; 目标区预填的字数
        MOV DI,6000H         ; 目标区起始偏移
        MOV AX,0FFFFH        ; 使用与源区不同的初值
        REP STOSW            ; 将目标区逐字预填为FFFFH

        MOV DX,1             ; 若以下校验失败，DX=1表示源数据错误
        MOV CX,NWORDS        ; 源区读回检查的字数
        MOV SI,3000H         ; 重新指向源区首字
        XOR AX,AX            ; 独立生成预期字值，从0000H开始
CHECK_DATA:
        CMP [SI],AX          ; 读回源区的字，与预期值比较
        JNE ERROR            ; 写入读回错误，直接判失败
        ADD SI,2             ; 指向下一个字
        INC AX               ; 生成下一个预期值
        LOOP CHECK_DATA      ; 检查全部源数据

        MOV CX,NWORDS        ; 复制长度，单位改为字
        MOV SI,3000H         ; 重新设置源区起点
        MOV DI,6000H         ; 重新设置目标区起点
        CALL Move            ; 保留实验一的Move子程序调用

BEFORE_COMPARE:
        MOV DX,2             ; 若以下校验失败，DX=2表示复制错误
        MOV CX,NWORDS        ; 比较长度，单位为字
        MOV SI,3000H         ; 复制后必须重置源指针
        MOV DI,6000H         ; 复制后必须重置目标指针
        CLD                  ; 保证正向比较
        REPE CMPSW           ; 按字比较DS:[SI]和ES:[DI]
        JNE ERROR            ; 必须紧跟标志判断，末字错误也能发现

        MOV BP,1             ; 成功标志：BP=1
        XOR DX,DX            ; 无错误：DX=0
TRUE:   JMP $                ; 成功，原地循环供调试观察

ERROR:  XOR BP,BP            ; 失败标志：BP=0，DX保留错误类型
        JMP $                ; 失败，原地循环供调试观察

; Move：DS=ES，SI和DI是源、目标偏移，CX是字数。
; 调用后通常CX耗尽，SI/DI改变；零长度或相同地址时直接返回。
; 返回时恢复DF=0。
Move    PROC NEAR
        CLD                  ; 默认正向复制
        JCXZ Return          ; 长度为0时直接返回
        CMP SI,DI            ; 比较同段源目标起始偏移
        JZ Return            ; 同一地址，无需复制
        JNB Move1            ; SI>=DI，目标不高于源，正向复制

        ADD SI,CX            ; 源地址先增加CX
        ADD SI,CX            ; 再增加CX，共增加2*CX字节
        SUB SI,2             ; 指向源区最后一个字的起始地址
        ADD DI,CX            ; 目标地址先增加CX
        ADD DI,CX            ; 再增加CX，共增加2*CX字节
        SUB DI,2             ; 指向目标区最后一个字的起始地址
        STD                  ; 反向复制，每次地址减2

Move1:  REP MOVSW            ; 按字复制，CX每次减1，SI/DI每次变化2
Return: CLD                  ; 返回前恢复DF=0，不影响后续正向操作
        RET                  ; 返回主程序
Move    ENDP

START   ENDP
CODE    ENDS
        END START            ; 程序入口为START
