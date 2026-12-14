# BFC
A brainfuck compiler that leverages [NASM](https://www.nasm.us/) as its backend with `ld`

## Usage
```
usage: bfc.py [-h] [-o OUTPUT] [--version] filename

A brainfuck compiler

positional arguments:
  filename             The file path to the target

options:
  -h, --help           show this help message and exit
  -o, --output OUTPUT  The file path of the compiled executable, defaults to
                       ./bf.out
  --version            show program's version number and exit
```

## How it works
It translates brainfuck text to Linux x86_64 before sending it to NASM, and linking.

- The generated ELF executable allocates a 4Kb tape on startup.
- The pointer to the byte under the brainfuck cursor is stored in the `r12` register.

## Example

A [simple division program](https://gist.github.com/mkdqc/397e3862ed7bc21fee0ea766a4a3b054) is included. You may compile and run it with (Make sure bfc.py is executable `chmod +x ./bfc.py`)
```
./bfc.py ./bfprogs/division.bf && ./bf.out
```

## C-enviromnent
In ./c-environment/, you can find a main.c that contains function declarations for the assembly written functions of ./c-environment/bf.asm, this may be useful for writting an interpreter.

The functions defined in bf.h are

| C function         | Description  |
| ------------------ | ------------ |
| void tape_init()   | Initialize the virtual cursor to the first byte of the virtual brainfuck tape  NOTE: THIS MUST BE CALLED |
| char* tape_ptr()   | Returns a pointer to the first element of the virtual brainfuck tape |
| char* cursor_ptr() | Returns a pointer to the byte under which the virtual brainfuck is |
| void add()         | Brainfuck + |
| void sub()         | Brainfuck - |
| void left()        | Brainfuck > |
| void right()       | Brainfuck < |
| void dot()         | Brainfuck . |
| void comma()       | Brainfuck , |

N.B.: Notice that there are no loop instructions. This is because loops are handled directly with assembly using `jmp` instructions and labels
