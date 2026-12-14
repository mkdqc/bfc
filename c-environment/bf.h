/*
 * A Header file with declarations for the functions in bf.asm
 */
#ifndef BF_H_
#define BF_H_

// Returns a pointer to the first element of the virtual brainfuck tape
char*
tape_ptr();

// Returns a pointer to the byte under which the virtual brainfuck is
char*
cursor_ptr();

// Initialize the virtual cursor to the first byte of the virtual brainfuck tape  NOTE: THIS MUST BE CALLED
void
tape_init();
/* This is current equivalent to __asm__("mov r12, [rel bf_tape]") */

// Brainfuck Operation: +
void
add();

// Brainfuck Operation: -
void
sub();

// Brainfuck Operation: >
void
left();

// Brainfuck Operation: <
void
right();

// Brainfuck Operation: .
void
dot();

// Brainfuck operation: ,
void
comma();

#endif // BF_H_
