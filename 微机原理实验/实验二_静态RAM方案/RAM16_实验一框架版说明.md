# 实验二：基于实验一 Move 框架的版本

当前主程序是 [RAM16.ASM](D:/Legion/Downloads/微机原理资料包/实验二_静态RAM方案/RAM16.ASM)。保留原来的三个段、START/Move 过程、CALL Move 调用和 TRUE/ERROR 分支；未加入厂家数码管库，基础实验可独立调试。

## 相对于你给出的实验一代码的修改

1. 保留 `_STACK SEGMENT STACK / DW 100 DUP(?)`，在开始处显式初始化 SS、SP。SP=200 是十进制，等于100个字的大小，保证 CALL/RET 有可用堆栈。
2. 保留 MOV AX,DATA / MOV DS,AX / MOV ES,AX / NOP，随后设置 DS=ES=8000H，访问 B4 的 mCS0 外部存储器窗口。ASSUME 只是汇编器声明，不能让 CPU 自动使用外接 RAM；单独使用 DATA 的段值，可能仍然测试的是仿真 RAM。
3. 加入源区按字递增赋值，每个字地址加2、字值加1；另把目标区预填 FFFFH，并在复制前检查源区读回值。
4. 用 NWORDS 表示字数，替换原来的100H字节长度；MOVSB/CMPSB 分别改为 MOVSW/CMPSW。
5. 保留 Move 中 CMP SI,DI、JZ、JNB 和 STD 的结构。倒序复制时，两个指针都改到“起点+2*CX-2”。用连续两次 ADD 指令实现增加2*CX，CX仍保存字数。
6. Move 新增零长度返回判断，并在返回前用 CLD 恢复方向标志。主程序比较前仍按原框架执行 CLD。
7. TRUE 保留成功自循环；ERROR 保留失败自循环。BP=1/DX=0为成功，BP=0/DX=1为源区读回错误，BP=0/DX=2为复制校验错误。

## 字数与地址

讲义要求有矛盾：3000H～301FH只有32字节，即16个字；完整0000H～001FH则有32个字。

| 参数 | 字值 | 源区字节范围 | 目标区字节范围 |
|---|---|---|---|
| NWORDS EQU 10H，默认 | 0000H～000FH | 3000H～301FH | 6000H～601FH |
| NWORDS EQU 20H | 0000H～001FH | 3000H～303FH | 6000H～603FH |

DS=ES=8000H时，源和目标实际物理起点分别为83000H、86000H。在存储器窗口中核对地址类型，避免把段内偏移当物理地址。

## 为什么仍保留倒序复制

本实验SI=3000H、DI=6000H，按原框架会进入倒序分支。虽然两块数据不重叠，倒序也能得到正确结果；保留它是为了延续实验一的Move结构。若将其作为一般子程序使用，本版本约定DS=ES、区间不越过段边界；仅比较两个偏移不足以处理不同段的任意物理区间。

NWORDS=10H时，倒序起始SI=301EH、DI=601EH，复制后SI=2FFEH、DI=5FFEH、CX=0。随后主程序重新设置SI、DI、CX再正序比较；不能拿复制结束时的指针直接比较。

## 调试

- 在 CHECK_DATA 停下时，源区应为0000H～000FH，目标区为FFFFH。
- 在 BEFORE_COMPARE 停下时，复制已经结束，可以把目标首字或末字改坏再继续，验证ERROR分支。
- 正常结果停在TRUE：BP=1、DX=0。错误结果停在ERROR后的自循环：BP=0、DX为1或2。
- 正常比较结束时SI=3020H、DI=6020H、CX=0。
- 最后一个字出错时CX同样可能为0，必须使用JNE根据ZF判断，不能只看CX。

已通过14组基础机器码仿真：16/32字正常执行和三种注入错误各一组，共8组；Move的向高/低地址重叠、不重叠双向、同址、零长度，共6组。检查了保护区、堆栈返回及DF恢复。仿真以临时常量代替链接段值，CALL/RET使用8086的16位编码；未在原版TASM/TLINK或真实硬件上验证。

先前增强版另保留为 [RAMEXT.ASM](D:/Legion/Downloads/微机原理资料包/实验二_静态RAM方案/RAMEXT.ASM)，其显示库配置不属于当前RAM16基础版。

## 完整源码

下面源码与RAM16.ASM一致。ASM文件采用GBK编码，便于旧版星研查看中文注释；本说明采用UTF-8。

```asm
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

```
