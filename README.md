# BFC

A brainfuck compiler that leverages [NASM](https://www.nasm.us/) as its backend in tandem with `ld` for linking.

NO LIBC

## Usage

```
usage: bfc.py [-h] [-o OUTPUT] [-c] [-s] [--version] filename

A brainfuck compiler

positional arguments:
  filename             The file path to the target

options:
  -h, --help           show this help message and exit
  -o, --output OUTPUT  The file path of the compiled executable, defaults to ./bf.out
  -c, --obj            Only compile an object file
  -s, --assembly       Only generate a nasm-ready assembly file
  --version            show program's version number and exit
```

## What & How

It translates brainfuck text to Linux x86_64 assembly before sending it to NASM, then linking.

- The generated ELF executable allocates a 4Kb tape on startup. As of now, this is not configurable.
- The pointer to the byte under the brainfuck cursor is stored in the `r12` register.

## Example

A [simple division program](https://gist.github.com/mkdqc/397e3862ed7bc21fee0ea766a4a3b054) for 2 two-digit numbers is included. You may compile and run it with

```
./bfc.py ./bfprogs/division.bf && ./bf.out
```

(Make sure bfc.py is executable `chmod +x ./bfc.py`)
The division program takes 4 bytes as inputs. Byte 0-1 are the first and second digits of the first number. You know what byte 2-3 is.

```
$ ./bf.out
1002 # This is our input, it could've been split over multiple lines
05R:0 # Brainfuck output
```

The number after R: is the remainder

## C-enviromnent

In ./c-environment/, you can find a bf.h header file that contains function declarations for the functions defined in bf.asm. A Makefile is also included. This may be useful for writting an interpreter or debugger.

The functions defined in bf.h are

| C function         | Description  |
| ------------------ | ------------ |
| void tape_init()   | Initialize the virtual cursor to the first byte of the virtual brainfuck tape  NOTE: THIS MUST BE CALLED |
| char* tape_ptr()   | Returns a pointer to the first element of the virtual brainfuck tape |
| char* cursor_ptr() | Returns a pointer to the byte under which the virtual brainfuck is |
| void add()         | (Brainfuck) + |
| void sub()         | (Brainfuck) - |
| void left()        | (Brainfuck) > |
| void right()       | (Brainfuck) < |
| void dot()         | (Brainfuck) . |
| void comma()       | (Brainfuck) , |

N.B.: Notice that there are no loop instructions. This is because loops are handled directly by the compiler with assembly using `jmp` instructions and labels.
