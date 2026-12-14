; A collection of C functions to debug the virtual bf tape and interact with it in standardized ways
; TODO: This may be useful for an interpreter/debugger
; 
; NOTE: (when using 'virtual' as an adjective, i'm referring to brainfuck concepts)
;
; What this is and How it works
; - The virtual memory tape is in .data at [rel bf_tape]
; - r12 is a pointer to the byte under the virtual brainfuck cursor.
; - r12 is initialized to [rel bf_tape] with the function void tape_init();
;

global tape_init  ; C: void  tape_init();

global tape_ptr   ; C: char* tape_ptr();
global cursor_ptr ; C: char* cursor_ptr();

global add   ; + | C: void add()
global sub   ; - | C: void sub()
global left  ; < | C: void left()
global right ; > | C: void right()
global dot   ; . | C: void dot()
global comma ; , | C: void comma()


section .data
    bf_tape times 4096 db 0 ; Our memory tape, preallocated with 4Kb, preinitialized to all 0's

section .text
tape_ptr: 
    lea rax, [rel bf_tape] ; Load the PIE compatible address of bf_tape into rax for return
    ret
cursor_ptr: 
    mov rax, r12 ; Load the current PIE compatible address of the virtual brainfuck cursor into rax for return
    ret
; init
tape_init:
    lea r12, [rel bf_tape]
    ret

; +
add:
    inc [r12]
    ret

; -
sub:
    dec [r12]
    ret

; >
left:
    inc r12
    ret

; <
right:
    dec r12
    ret

; ,
comma:
    mov rax, 0 ; sys_read
    mov rdi, 0 ; file descriptor: stdin
    mov rsi, r12 ; pointer to allocated byte
    mov rdx, 1 ; bytes to read: read 1 byte
    syscall
    ret

; .
dot:
    mov rax, 1 ; sys_write
    mov rdi, 1 ; file descriptor: stdout
    mov rsi, r12 ; ptr to char
    mov rdx, 1 ; bytes to write: write 1 byte
    syscall
    ret
