#include <stdio.h>

#include "include/bf.h"

// TODO: Cross-compiler global r12 variable
// I'm so dissapointed that clang won't let me bind this globally

void
print_byte ()
{
    register void *cursor_at __asm__ ("r12");
    printf ("%02x", *(u8 *)cursor_at);
}

/* INTEGERS */
void
print_u8 ()
{
    register void *cursor_at __asm__ ("r12");
    printf ("%u", *(u8 *)cursor_at);
}
void
print_u16 ()
{
    register void *cursor_at __asm__ ("r12");
    printf ("%ul", *(u16 *)cursor_at);
}
void
print_u32 ()
{
    register void *cursor_at __asm__ ("r12");
    printf ("%u", *(u32 *)cursor_at);
}
void
print_u64 ()
{
    register void *cursor_at __asm__ ("r12");
    printf ("%lu", *(u64 *)cursor_at);
}

/* FLOATS */
void
print_f ()
{
    register void *cursor_at __asm__ ("r12");
    printf ("%f", *(f *)cursor_at);
}
