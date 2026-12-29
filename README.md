# BFC

A Linux amd64 compiler written in Python for [Brainfuck](https://brainfuck.net/learn) and a
superset that supports the [SysV ABI](https://refspecs.linuxfoundation.org/elf/mipsabi.pdf)
through two new characters: `@` & `!`

- `@` is for function binding
- `!` is for invoking functions

No libc dependency

<!--toc:start-->
- [BFC](#bfc)
  - [Features](#features)
  - [Usage](#usage)
  - [What and How](#what-and-how)
  - [Examples](#examples)
    - [Standalone executable (NO LIBC)](#standalone-executable-no-libc)
    - [Standalone Executable (LIBC)](#standalone-executable-libc)
    - [Object file](#object-file)
  - [C ABI](#c-abi)
    - [How to use the C ABI](#how-to-use-the-c-abi)
    - [C ABI Example](#c-abi-example)
    - [C ABI types](#c-abi-types)
  - [Limitations](#limitations)
  - [C-enviromnent](#c-enviromnent)
  - [Clankers](#clankers)
<!--toc:end-->

## Features

- Generates ELF-64 executables, .o and .nasm files from Brainfuck code and the bfc superset.
- Links with glibc
- Links .o files to Brainfuck
- Links .a libraries
- A superset of Brainfuck with two new characters `@` & `!`

## Usage

```text

usage: bfc.py [-h] [-o OUTPUT] [-l [LINKS ...]] [-c] [-s] [-a]
              [--symbol SYMBOL] [-r] [--version]
              filename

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
  -r, --raw             Disable compression of sequential +/- >/< instructions
  --version             show program's version number and exit
```

>[!NOTE]
>To generate an executable with libc, you must specify main as the symbol.

## What and How

It translates brainfuck text to Linux x86_64 assembly before sending it to NASM,
then linking with gcc(glibc) or ld (no libc)

- The generated ELF executable allocates 4Kb for the brainfuck tape on startup.
- The pointer to the byte under the brainfuck cursor is stored in the `r12` register.

>[!WARNING]
>As of now, the tape length is not dynamic or configurable through the commandline.

## Examples

### Standalone executable (NO LIBC)

A [simple division program](<https://gist.github.com/mkdqc/397e3862ed7bc21fee0ea766a4a3b054>)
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

## C ABI

This compiler includes a variant of brainfuck that enables (SysV x86_64)[https://raw.githubusercontent.com/wiki/hjl-tools/x86-psABI/x86-64-psABI-1.0.pdf] C ABI function calls

It is limited to functions with 6 parameters or less of the class INTEGERS.
The class INTEGERS is defined in the [SysV documentation](https://raw.githubusercontent.com/wiki/hjl-tools/x86-psABI/x86-64-psABI-1.0.pdf).

You can of course work around those limitations by creating C wrapper functions.
f_2u32 & u32_2f are examples of this in bfstd in `./bf-std/bfmath1.c`.

### How to use the C ABI

Functions may be declared from brainfuck using the `@` character.
A declaration requires a byte value to assign to the function.
The byte value effectively functions as an identifier for this linked function.
A byte value is a number between 0-255.
To call your function, you must set the first cell of the tape to
the assigned byte value and the following bytes to its arguments
Once this is set up, use `!` to call.
...Kind of like a syscall!

Here is an example that uses the bfc [standard library (bfcstd)](#bfcstd)

```text
@0 is add_u8 u8 u8 -> u8
@1 is print_u8 u8

Notice that void returning functions have no trailing arrow

> We want to call the function add, so let's leave cell(0) = 0

+++
>
+++ +++
Let's add 3 and 6.

The return value is written starting from our brainfuck cursor
<

Let's call the function with '!'

<+ let's set cell(0) to 1 to invoke print_u8 this time

And call it !

+++ +++ +++ .
Lets also print a \n

```

An example that doesn't use bfstd is included. You can find it in `./bfprogs/printf_67.bf`

### C ABI Example

Compilation

```bash
# We need --symbol main to link with libc
./bfc.py --symbol main bfprogs/printf_67.bf -l bfstd/bfstd.a
```

Execution

```bash
$ ./bf.out
7
```

>[!NOTE]
>`*` is a special bfc type: a value of this type is understood as an offset from
the beginning of the brainfuck tape.
It is used to pass pointers that point inside the brainfuck tape.

>[!TIP]
>
>- A C pointer is just a u64
>- Unless you've declared a function, `!` acts as a normal character and
is ignored by the compiler.

### C ABI types

| bfc type | width     | Usage |
| -------- | --------- | ----- |
| u8       | 8 bits    | (unsigned) char etc.. |
| u16      | 16 bits   | uin16_t etc... |
| u32      | 32 bits   | int etc... |
| u64      | 64 bits   | uint644_t ptrdiff_t etc... |
| *        | 64 bits   | all pointers you own |
| cptr     | 64 bits   | UNIMPLEMENTED all pointers you don't own |

## Limitations

- There is no way to compile into -m32 code though i want there to be.
- You can probably seriously optimize your brainfuck program with compiler flags but bfc does not do any of that as of now.
- The C ABI is notoriously a ***** to work with when it comes to structs, so they're not supported though they might work in some cases.
- bfc only knows how to link with glibc through gcc for now
- No static executables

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
