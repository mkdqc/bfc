# BFC

<!--toc:start-->
- [BFC](#bfc)
  - [Usage](#usage)
  - [What and How](#what-and-how)
  - [Example](#example)
    - [Standalone executable (NO LIBC)](#standalone-executable-no-libc)
    - [Standalone Executable (LIBC)](#standalone-executable-libc)
    - [Object file](#object-file)
  - [C ABI](#c-abi)
    - [How to use the C ABI](#how-to-use-the-c-abi)
    - [C ABI Example](#c-abi-example)
    - [C ABI types](#c-abi-types)
  - [KNOWN ISSUES, LIMITATIONS AND POSSIBLE IMPROVEMENTS](#known-issues-limitations-and-possible-improvements)
  - [C-enviromnent](#c-enviromnent)
  - [Clankers](#clankers)
<!--toc:end-->

A Sysv x86_64 compiler for the esoteric programming language [Brainfuck](https://brainfuck.net/learn) that supports the [System_V_ABI](https://raw.githubusercontent.com/wiki/hjl-tools/x86-psABI/x86-64-psABI-1.0.pdf)] through two new brainfuck characters `@` & `!`.

- `@` is for declarations.
- `!` is for invoking a function call

## Features

- Generates SysV elf64 executables, .o files and .s (nasm) files from Brainfuck code.
- Links with glibc
- Links .o files
- Links .a and .so libraries
- A new character for invoking a function call `!`
- A new character for declaring C ABI functions `@`

See [KNOWN ISSUES, LIMITATIONS AND POSSIBLE IMPROVEMENTS](#known-issues-limitations-and-possible-improvements) for what bfc doesn't (yet?) do.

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

You can of course work around those limitations by creating C wrapper functions that take ints, convert them to floats and call a function that needs floats, for example.

>[!WARNING]
> bfc does not yet return the return value to brainfuck bc i have to go to sleep lowkey

### How to use the C ABI

Functions may be declared from brainfuck using the `@` character.
A declaration requires a byte value to assign to the function.
The byte value effectively functions as an identifier for this linked function.
A byte value is a number between 0-255.
To call your function, you must set the first cell of the tape to
the assigned byte value and the following bytes to its arguments
Once this is set up, use `!` to call.
...Kind of like a syscall!

### C ABI Example

This is a brainfuck program written for bfc that links printf and calls it to print a number

```bf
# File: bfprogs/printf_67
@1 is printf * u32

+ Let's set cell(0) to 1 to call printf
>
The next 8 bytes are the offset from the beginning of the tape as a u64 to
the beginning of our string format buffer
+ We have to offset the cell(0) that is used for the function call
++++ 
++++ the type '*' is 8 bytes on x64_86 so let's offset by 8

Now also need to add the offset of both our u32
++++ 1st u32
>>>>
>>>> Let's move past the end of the u64 to write the first u32 we want to display

+++ +++
>>>>
Now let's write the format string

Ascii of % is 37
++++++ ++++++ ++++++ 6x3 is 18
++++++ ++++++ ++++++ 36
+                    37
>
Ascii of d is 100
+++++ +++++ +++++ +++++ +++++ 5x5 is 25
+++++ +++++ +++++ +++++ +++++ 50
+++++ +++++ +++++ +++++ +++++ 75
+++++ +++++ +++++ +++++ +++++ 100
>
Ascii of \n is 10
+++++ 5
+++++ 10
>

The buffer is initialized to all 0's so \0 is already here

The tape should now look something like this
(1; 1 plus 8 plus 4 is 13; 67; 0; 0; 0; '%'; 'd'; '\n'; 0; etc)

Let's call our function
!
Let's edit the number and do it again
<<< buffer <<<< u32
+
!
```

Compilation

```bash
# We need --symbol main to link with libc
./bfc.py --symbol main bfprogs/printf_67.bf
```

Execution

```bash
$ ./bf.out
6
7
```

[!NOTE]
`*` is a special bfc type: a value of this type is understood as an offset from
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

## KNOWN ISSUES, LIMITATIONS AND POSSIBLE IMPROVEMENTS

- There is no way to compile into -m32 code though i want there to be.
- jmps might not be the most optimal way of compiling `[` and `]`. I have no idea.
- You can probably seriously optimize your brainfuck program with compiler flags but bfc does not do any of that as of now.
- The C ABI is notoriously a ***** to work with when it comes to structs. struct {int, int} may work if you pass it as a u64 idk.
- There is no way to easily pass floats or doubles.
- bfc only knows how to link with glibc through gcc for now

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
