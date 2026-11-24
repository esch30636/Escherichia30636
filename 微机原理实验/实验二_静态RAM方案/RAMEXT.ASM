; Experiment 2: two 62256 chips, word write/copy/verify on SUN EMU86.
; TASM/MASM 8086 syntax. ASCII source for older XingYan installations.
; NWORDS=10H: 3000H..301FH -> 6000H..601FH, values 0000H..000FH.
; NWORDS=20H: 3000H..303FH -> 6000H..603FH, values 0000H..001FH.
; SHOW_LED=0: self-contained; BP=1 means PASS, BP=0 means FAIL.
; SHOW_LED=1: also link the manufacturer's InitKeyDisplay/Display8 code.
; Never load/run this hardware experiment under ordinary PC DOS.

.8086
NWORDS   EQU 10H                 ; Number of WORDS, not number of bytes.
RAMSEG   EQU 8000H               ; Physical RAM window chosen at 80000H.
SRCOFF   EQU 3000H               ; Source starts at physical 83000H.
DSTOFF   EQU 6000H               ; Destination starts at physical 86000H.
SHOW_LED EQU 0                   ; Set to 1 only after adding the LED library.

IF SHOW_LED
EXTRN InitKeyDisplay:NEAR, Display8:NEAR
ENDIF

_STACK SEGMENT PARA STACK 'STACK'
    DW 128 DUP (?)              ; 256-byte stack in emulator RAM.
StackTop LABEL WORD
_STACK ENDS

_DATA SEGMENT WORD PUBLIC 'DATA'
DisplayBuffer DB 8 DUP (0)       ; Library digit codes: 0 or 1, not ASCII.
_DATA ENDS

CODE SEGMENT WORD PUBLIC 'CODE'
ASSUME CS:CODE, SS:_STACK, DS:NOTHING, ES:NOTHING

START:
    MOV AX,_STACK               ; Select the local stack segment.
    MOV SS,AX                   ; MOV SS inhibits interrupts through MOV SP.
    MOV SP,OFFSET StackTop      ; Set SP immediately after changing SS.
    MOV AX,RAMSEG               ; Select external B4 SRAM, not local data RAM.
    MOV DS,AX                   ; LODSW / CMPSW source segment.
    MOV ES,AX                   ; STOSW / MOVSW / CMPSW destination segment.
    CLD                         ; Word string operations advance by two bytes.
    XOR BP,BP                   ; Default status: not yet passed.

    MOV DI,SRCOFF               ; First source word address.
    XOR AX,AX                   ; First source value is 0000H.
    MOV CX,NWORDS               ; Number of source words.
INIT_SOURCE:
    STOSW                       ; ES:[DI] <- AX; DI <- DI+2.
    INC AX                      ; Next word value, increment by one.
    LOOP INIT_SOURCE            ; CX <- CX-1; repeat while CX is nonzero.

    MOV DI,DSTOFF               ; Select the destination area.
    MOV AX,0FFFFH               ; Make stale/uncopied destination data visible.
    MOV CX,NWORDS               ; Exactly the same number of words.
    REP STOSW                   ; Fill destination, advance DI by 2*NWORDS.

    MOV SI,SRCOFF               ; Check source AFTER filling destination.
    XOR BX,BX                   ; Expected first word is 0000H.
    MOV CX,NWORDS               ; Source verification word count.
CHECK_SOURCE:
    LODSW                       ; AX <- DS:[SI]; SI <- SI+2.
    CMP AX,BX                   ; Compare readback with independently known data.
    JNE SOURCE_BAD              ; Reject a bad write or source/destination alias.
    INC BX                      ; Next expected word value.
    LOOP CHECK_SOURCE           ; Continue checking all source words.

BEFORE_COPY:
    MOV SI,SRCOFF               ; Reset source pointer after verification.
    MOV DI,DSTOFF               ; Reset destination pointer after filling it.
    MOV CX,NWORDS               ; MOVSW counts WORDS.
    REP MOVSW                   ; DS:[SI] -> ES:[DI], both pointers advance by 2.

BEFORE_COMPARE:
    MOV SI,SRCOFF               ; Reset source pointer after the copy.
    MOV DI,DSTOFF               ; Reset destination pointer after the copy.
    MOV CX,NWORDS               ; Reset comparison count after REP exhausted CX.
    REPE CMPSW                  ; Compare words until unequal or CX becomes zero.
    JNE COPY_BAD                ; Check ZF immediately; a final-word error counts.

    MOV BP,1                    ; PASS status for register inspection.
    XOR DX,DX                   ; DX=0: no error.
    JMP RESULT_READY            ; Enter the status display/hold path.

SOURCE_BAD:
    XOR BP,BP                   ; FAIL status.
    MOV DX,1                    ; DX=1: source readback differs from expected.
    JMP RESULT_READY            ; Do not copy invalid source data.

COPY_BAD:
    XOR BP,BP                   ; FAIL status.
    MOV DX,2                    ; DX=2: source/destination comparison failed.

RESULT_READY:
IF SHOW_LED
    MOV AX,_DATA                ; Library buffer is in LOCAL data RAM.
    MOV DS,AX                   ; Do not leave DS pointing at external SRAM.
    MOV ES,AX                   ; Also select local data RAM for string stores.
    ASSUME DS:_DATA, ES:_DATA
    CLD                         ; Fill buffer in increasing address order.
    XOR AL,AL                   ; Default digit code is 0 (FAIL).
    CMP BP,1                    ; Was the RAM test successful?
    JNE FILL_DISPLAY            ; Failure keeps digit code 0.
    INC AL                      ; Success uses digit code 1.
FILL_DISPLAY:
    LEA DI,DisplayBuffer        ; Local eight-byte display buffer.
    MOV CX,8                    ; Eight digit codes.
    REP STOSB                   ; Store eight 0s or eight 1s, not raw segment codes.
    CALL InitKeyDisplay         ; Manufacturer's 8255/display initialization.
DISPLAY_LOOP:
    LEA SI,DisplayBuffer        ; Reset SI before every library call.
    CALL Display8               ; Scan the eight digits through the 8255 driver.
    JMP DISPLAY_LOOP            ; Keep refreshing the multiplexed display.
ELSE
RESULT_HOLD:
    JMP RESULT_HOLD             ; Inspect BP/DX and RAM; stop using the debugger.
ENDIF

CODE ENDS
END START
