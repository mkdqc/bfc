# bfc std

This is the standard library for the augmented variant of Brainfuck bfc provides.
It is written in C.

| Module    | Depends on LIBC | Description |
| ------    | --------------- |-----------  |
| bfmath1.o | Yes             | Basic integer/floating arithmetic (+-*/) and conversion functions |
| bfio.o    | No              | Extended IO for NULL-terminated strings, printing integers, floats and the entire tape.
