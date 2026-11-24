; 实验二：静态存贮器16位读写实验，沿用code1.txt的结构
; 本版处理16个字：3000H～301FH，依次写入0000H～000FH。
; 若需写入0000H～001FH，将三处MOV CX,10H改为MOV CX,20H。
; 此时源区扩展到3000H～303FH，目标区扩展到6000H～603FH。
 
_STACK SEGMENT STACK          ; 定义堆栈段
       DW 100 DUP(?)          ; 分配100个未初始化的字，共200字节
_STACK ENDS                   ; 堆栈段定义结束
 
DATA SEGMENT                  ; 保留原代码的数据段
DATA ENDS                     ; 数据段定义结束
 
CODE SEGMENT                  ; 定义代码段
START PROC NEAR               ; 定义主程序，为段内过程
       ASSUME CS:CODE, DS:DATA, SS:_STACK ; 段声明，不改变寄存器
 
       MOV AX,8000H           ; 外接RAM段地址先放入AX
       MOV DS,AX              ; 源段DS=8000H，3000H对应物理83000H
       MOV ES,AX              ; 目标段ES=8000H，6000H对应物理86000H
       NOP                    ; 空操作，可设断点观察，本身不会暂停
 
       MOV CX,10H             ; 准备写16个字，共32字节
       MOV SI,3000H           ; SI指向源区第一个字
       MOV AX,0000H           ; 第一个待写字值为0000H
WRITE_DATA:                   ; 源区按字赋值的循环入口
       MOV [SI],AX            ; 将AX的16位字写入DS:SI
       ADD SI,2               ; 每个字占2字节，指向下一个字
       INC AX                 ; 字值加1，依次为0000H～000FH
       LOOP WRITE_DATA        ; CX减1，未减到0则继续赋值
 
       MOV CX,10H             ; 设置复制字数为16
       MOV SI,3000H           ; 重新指向源区起点
       MOV DI,6000H           ; DI指向目标区起点
       CALL Move              ; 调用Move，记录返回地址后执行子程序
 
       MOV CX,10H             ; 重新设置比较字数为16
       MOV SI,3000H           ; 复制后需重新设置源指针
       MOV DI,6000H           ; 复制后需重新设置目标指针
       CLD                    ; DF=0，比较时指针向高地址移动
       REPE CMPSW             ; 逐字比较，相等且CX非0则继续
       JNE ERROR              ; 若比较发现不等，跳到ERROR
TRUE:  JMP $                  ; 比较成功，在当前指令处循环
ERROR: JMP $                  ; 比较失败，在当前指令处循环

Move PROC NEAR                ; 定义按字复制子程序，约定DS=ES
       CLD                    ; DF=0，默认从低地址向高地址复制
       CMP SI,DI              ; 按无符号数比较源、目标起始偏移
       JZ Return              ; SI=DI，同段同址，无需复制
       JNB Move1              ; SI>=DI，跳到正向复制
       ADD SI,CX              ; SI先增加CX
       ADD SI,CX              ; SI再增加CX，共增加2×字数
       SUB SI,2               ; SI指向最后一个字的起始地址
       ADD DI,CX              ; DI先增加CX
       ADD DI,CX              ; DI再增加CX，共增加2×字数
       SUB DI,2               ; DI指向目标区最后一个字
       STD                    ; DF=1，改为从高地址向低地址复制
Move1: REP MOVSW              ; 每次复制1个字，CX减1，指针变化2
Return: RET                   ; 取回返回地址，回到CALL后继续执行
Move ENDP                     ; Move子程序定义结束
START ENDP                    ; START主程序定义结束
CODE ENDS                     ; 代码段定义结束
       END START              ; 结束