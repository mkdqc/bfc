THIS IS A PLAN AND IS NOT IMPLEMENTED

## C ABI

(THIS IS NOT IMPLEMENTED YET)

Functions may be called from brainfuck using the ! character.
To declare an external function in this variant of brainfuck, you first assign
your function to a byte value i.e. between 0-255.
Then when you want to call it, you set [0] to the assigned byte value and the
following bytes to its arguments however many bits they are, then use `!` to call.
...Kind of like a syscall!

### C ABI Example

```bf
0 is add u32 u32 -> u32
1 is printf * u32 u32 -> u32  // * is a special pointer, read about it in the note
2 is InitWindow * u32 u32 // Void functions simply don't have a trailing ->

+ Let's set cell(0) to 1 to call printf
>
The next 8 bytes are the offset from the beginning of the tape as a u64 to
the beginning of our string format buffer.
+ We have to offset the cell(0) that is used for the function call
++++ 
++++ * is 8 bytes on x64_86, so let's offset by 8

Now also need to add the offset of both our u32
++++ 1st u32
++++ 2nd u32
>>>>
>>>> Let's move past the end of the u64 to write the first u32 we want to display

+++++ +++++
+++++ +++++
+++++ +++++
+++++ +++++
+++++ +++++
+++++ +++++
+++++ ++    Mystery number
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

The buffer is initialized to all 0's so \0 is already here

The tape should now look something like this
[0, 1+8+4+4=17, 6, 0, 0, 0, 7, 0, 0, 0, '%' or 37, 'd' or 100]

Let's call our function! (We literally called it with that exclamation mark)
```

Compilation output

```bash
$ ./bfc.py -f main \ # This is a standalone executable that uses libc
-l ./libraylib.a  \ We need raylib to find InitWindow
-l ./add.o \ Our custom add function
c_abi_example.bf
-o c_abi_helloworld.out

add u32 u32 -> u32 (Brainfuck code `1`) is never used.
InitWindow * u32 u32 (Brainfuck code `1`) is never used.
```

Execution output

```bash
$ ./c_abi_helloworld.out
67
```

[!NOTE]
`*` is a special bfc type: a value of this type is used as an offset from the beginning of the brainfuck tape.
It is used to pass pointers to memory you own.
0 does not get translated and is nullptr.

[!TIP]

- A C pointer is just a u64
- Unless you've declared a function, `!` acts as a normal character and is ignored by the compiler.

### C ABI types

| bfc type | width     | Usage |
| -------- | --------- | ----- |
| u8       | 8 bits    | (unsigned) char etc.. |
| u16      | 16 bits   | uin16_t etc... |
| u32      | 32 bits   | int etc... |
| u64      | 64 bits   | all pointers you don't own. |
| *        | 64 bits   | all pointers you own |

You can't use pointers you don't own directly, you have to memcpy them or something first.

## KNOWN ISSUES AND LIMITATIONS

First and foremost, this is literally unusable. Brainfuck does not have any concept of functions or other abstraction tools, which already makes ADDITION AND SUBSTRACTION HARD.

- There is no way to compile -m32 code though i want there to be.
- You can probably seriously optimize your brainfuck program with compiler flags but bfc does not do any of that as of now.
- bfc does not compile successive `+` and `-` into single add/sub instructions.
- jmps might not be the most optimal way of compiling `[` and `]`. I have no idea.
- The C ABI is notoriously a ***** to work with when it comes to structs. struct {int, int} may work if you pass it as a u64 idk.
- There is no way to pass floats or doubles for now.
