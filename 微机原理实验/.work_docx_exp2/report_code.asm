_STACK SEGMENT STACK          ; 定义堆栈段
       DW 100 DUP(?)          ; 100个字，共200字节
_STACK ENDS

DATA   SEGMENT                ; 保留数据段结构
DATA   ENDS

CODE   SEGMENT                ; 定义代码段
START  PROC NEAR              ; 主程序
       ASSUME CS:CODE, DS:DATA, SS:_STACK
       MOV AX,DATA            ; 原数据段初始化
       MOV DS,AX              ; 初始化DS
       MOV ES,AX              ; 初始化ES
       NOP                    ; 空操作，便于调试观察

       MOV AX,8000H           ; B4外接RAM段地址
       MOV DS,AX              ; 设置源数据段
       MOV ES,AX              ; 设置目标数据段

       MOV CX,10H             ; 16个字
       MOV SI,3000H           ; 源区起点
       MOV AX,0000H           ; 首个字值
WRITE_DATA:
       MOV [SI],AX            ; 写入一个16位字
       ADD SI,2               ; 字地址增加2
       INC AX                 ; 字值增加1
       LOOP WRITE_DATA        ; 完成16个字的赋值

       MOV CX,10H             ; 复制16个字
       MOV SI,3000H           ; 重置源起点
       MOV DI,6000H           ; 设置目标起点
       CALL Move              ; 调用原框架的Move

       MOV CX,10H             ; 比较16个字
       MOV SI,3000H           ; 重置源起点
       MOV DI,6000H           ; 重置目标起点
       CLD                    ; DF=0，正向比较
       REPE CMPSW             ; 逐字比较两区数据
       JNE ERROR              ; 不相等则进入ERROR
TRUE:  JMP $                  ; 成功，原地循环
ERROR: JMP $                  ; 失败，原地循环

Move   PROC NEAR              ; 按字复制子程序
       CLD                    ; 默认正向复制
       CMP SI,DI              ; 比较同段源目标偏移
       JZ Return              ; 起点相同，无需复制
       JNB Move1              ; SI>=DI，正向复制

       ADD SI,CX              ; 源指针增加CX
       ADD SI,CX              ; 合计增加2×CX
       SUB SI,2               ; 指向源区最后一个字
       ADD DI,CX              ; 目标指针增加CX
       ADD DI,CX              ; 合计增加2×CX
       SUB DI,2               ; 指向目标区最后一个字
       STD                    ; DF=1，反向复制
Move1: REP MOVSW              ; 每次复制2字节
Return:RET                    ; 返回主程序
Move   ENDP                   ; Move定义结束
START  ENDP                   ; START定义结束
CODE   ENDS                   ; 代码段结束
       END START              ; 指定程序入口
