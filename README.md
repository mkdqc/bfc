# BFC

A brainfuck compiler that leverages [NASM](https://www.nasm.us/) as its backend.
(NO LIBC)

>[!WARNING]
>bfc only knows how to link with glibc through gcc.

## Usage

```bash
usage: bfc.py [-h] [-o OUTPUT] [-l [LINKS ...]] [-c] [-s] [-a] [--symbol SYMBOL]
[--version] filename

A brainfuck compiler

positional arguments:
  filename              The file path to the target

options:
  -h, --help            show this help message and exit
  -o, --output OUTPUT   Specify the file path of the compiled executable,
                        defaults to ./bf.out
  -l, --links [LINKS ...]
                        .o files to link with
  -c, --obj             Output the object file
  -s, --assembly        Ouput the assembly instructions
  -a, --only-artifacts  Stop compilation after -s or -c
  --symbol SYMBOL       Specify the symbol you want to give your bf code,
                        defaults to _start
  --version             show program's version number and exit
```

>[!NOTE]
>To generate an executable without libc, you may specify _start as the symbol.

## What and How

It translates brainfuck text to Linux x86_64 assembly before sending it to NASM,
then linking with gcc(glibc) or ld(no libc)

- The generated ELF executable allocates 4Kb for the brainfuck tape on startup.
- The pointer to the byte under the brainfuck cursor is stored in the `r12` register.

>[!WARNING]
>As of now, the tape length is not dynamic or configurable through the commandline.

## Example

### Standalone executable (NO LIBC)

A [simple division program]
(<https://gist.github.com/mkdqc/397e3862ed7bc21fee0ea766a4a3b054>)
for 2 two-digit numbers is included. You may compile and run it with

```
./bfc.py ./bfprogs/division.bf -o division.out && ./division.out
```

(Make sure bfc.py is executable `chmod +x ./bfc.py`)
The division program takes 4 bytes as inputs. Bytes 0-1 are the first and
second digits of the first number as an ascii digit. Bytes 2-4 are the digits of
the second number.

``` bash
$ ./division.out
10
02 # This is our input, it could've been on a single line. See caution note.
05R:0 # Brainfuck output
```

The number after R: is the remainder

>[!CAUTION]
>This compiler compiles brainfuck `,` into a function that systematically
>ignores `\n`. If this is wrong for your use case, a relatively simple hack
>would be writing your own c function and calling it through the abi.

### Standalone Executable (LIBC)

A hello world that uses libc printf is included. You may compile and run it with.

```bash
./bfc.py --symbol main ./bfprogs/printf_libc_helloworld.bf && ./bf.out
```

```bash
$ ./helloworld.out
Hello in Brainfuck!
```

>[!NOTE]
>Using main as your symbol automatically links glibc. Though convenient for most
>use cases, this is seriously akward if you're linking with mustl and thus WILL change.

### Object file

A bf source file that defines an add(u8 a, u8 b) function is included.

```
./bfc.py -f add ./bfprogs/add.bf
```

## C-enviromnent

In ./c-environment/, you can find a bf.h header file that contains function
declarations for the functions defined in bf.asm. A Makefile is also included.
This may be useful for writting an interpreter or debugger.

The functions defined in bf.h are

| C function         | Description   |
| ------------------ | ------------  |
| void tape_init()   | Initialize the virtual cursor to the first byte of the virtual brainfuck tape  NOTE: THIS MUST BE CALLED |
| char* tape_ptr()   | Returns a pointer to the first element of the virtual brainfuck tape |
| char* cursor_ptr() | Returns a pointer to the byte under which the virtual brainfuck is |
| void add()         | (Brainfuck) + |
| void sub()         | (Brainfuck) - |
| void left()        | (Brainfuck) > |
| void right()       | (Brainfuck) < |
| void dot()         | (Brainfuck) . |
| void comma()       | (Brainfuck) , |

N.B.: There are no loop instructions. This is because loops are handled directly by the compiler with assembly using `jmp` instructions and labels.

## Clankers

No Large Language Models (LLM) were involved in the writing or design of this seriously useless codebase.
