; Experiment 4, Group B. UTF-8 without BOM.
; AH = number of delay units; AL = active-low lamp code.
; Calibrate one delay unit to 0.5 s before checking real-time durations.
; Wiring assumed by this table:
; PA0/PA1/PA2 = east-west GREEN/YELLOW/RED
; PA4/PA5/PA6 = north-south GREEN/YELLOW/RED
; PA3 and PA7 remain high.

SSTACK SEGMENT STACK
    DW 100 DUP(?)
STACK_TOP LABEL WORD
SSTACK ENDS

CODE SEGMENT
ASSUME CS:CODE, DS:CODE, SS:SSTACK

; EW green: 3 s steady + 3 x (0.5 s off + 0.5 s on) = 6 s
; EW yellow: 4 s, with NS red held throughout.
; Then exchange EW and NS. Total cycle = 20 s after calibration.
LIGHTS DW 06BEH,01BFH,01BEH,01BFH
       DW 01BEH,01BFH,01BEH,08BDH
       DW 06EBH,01FBH,01EBH,01FBH
       DW 01EBH,01FBH,01EBH,08DBH
LIGHTS_END LABEL WORD

START:
    MOV AX,SSTACK
    MOV SS,AX
    MOV SP,OFFSET STACK_TOP
    PUSH CS
    POP DS
    CLD

    MOV DX,0273H
    MOV AL,80H
    OUT DX,AL
    MOV DX,0270H
    MOV AL,0FFH
    OUT DX,AL

RESTART:
    MOV SI,OFFSET LIGHTS
NEXT_LIGHT:
    LODSW
    OUT DX,AL
    MOV BL,AH
    CALL WWAIT
    CMP SI,OFFSET LIGHTS_END
    JB NEXT_LIGHT
    JMP RESTART

; Input: BL = delay units. Destroys BL, CX, DI.
; Preserves AX, DX, SI as required by the main loop.
; The original 5 x 30000 loop is retained pending calibration.
WWAIT:
    OR BL,BL
    JZ WAIT_DONE
WAIT_UNIT:
    MOV DI,5
WAIT_OUTER:
    MOV CX,30000
WAIT_INNER:
    LOOP WAIT_INNER
    DEC DI
    JNZ WAIT_OUTER
    DEC BL
    JNZ WAIT_UNIT
WAIT_DONE:
    RET

CODE ENDS
END START
