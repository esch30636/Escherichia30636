SSTACK SEGMENT PARA STACK 'STACK'
    DW 100 DUP(?)
SSTACK ENDS

CODE SEGMENT
ASSUME CS:CODE, SS:SSTACK

START:
    MOV DX,0273H 
    MOV AL,80H       
    OUT DX,AL;初始化8255，方式0，各口输出

    MOV DX,0272H
    MOV AL,08H;使能138，选择Y0

NEXT:
    OUT DX,AL;点灯

    MOV CX,0FFFFH  ;延时
D1:
    LOOP D1          

    INC AL    ;选择下一路
    CMP AL,10H   ;是否达到10H（非法状态）
    JB NEXT  ;未达到则继续

    MOV AL,08H        ;重新从Y0开始
    JMP NEXT          

CODE ENDS
END START
