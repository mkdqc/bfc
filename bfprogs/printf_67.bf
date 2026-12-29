# File: bfprogs/printf_67
# This is a brainfuck program written for bfc that links printf and calls it to print a number
# the option symbol set to main is necessary to compile this program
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

Modify the number and do it again!
<<<
<<<<
+
!
