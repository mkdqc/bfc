#!/usr/bin/env python3
import subprocess
from argparse import ArgumentParser
from tempfile import NamedTemporaryFile

# ---------------------------------------------------------------
# Static instructions, these can be translated statelessly into linux x86_64 assembly

# Allocates the tape and defines a read_byte function
ASM_BF_HEADER = """\
section .data
    bf_tape times 4096 db 0 ; Our memory tape, preallocated with 4Kb, preinitialized to all 0's

section .text
read_byte:
    mov rax, 0 ; sys_read
    mov rdi, 0 ; file descriptor: stdin
    mov rsi, r12 ; pointer to allocated byte
    mov rdx, 1 ; bytes to read: read 1 byte
    syscall

    ; Disregard NEWLINE by looping, this is why we need a function
    cmp [r12], 10
    je read_byte

    ret
"""

ASM_BFADD = """
    inc [r12]
"""

ASM_BFSUB = """
    dec [r12]
"""

ASM_BFLEFT = """
    dec r12
"""

ASM_BFRIGHT = """
    inc r12
"""

ASM_BFCOMMA = """
    call read_byte
    """

ASM_BFDOT = """
    mov rax, 1 ; sys_write
    mov rdi, 1 ; file descriptor: stdout
    mov rsi, r12 ; ptr to char
    mov rdx, 1 ; bytes to write: write 1 byte
    syscall
"""

ASM_BF_EXECUTABLE_RETURN = """

    mov rax, 60 ; exit syscall
    xor rdi, rdi ; return 0
    syscall
"""

ASM_BF_RETURN = """
mov rax, [rel bf_tape]
ret
"""


# -------------------- LOOP HANDLING --------------------
# Loop instructions cannot be compiled statelessly, we have to keep track of a loop stack. We also need a unique id for each loop in order to use jmp instructions
class LoopTracker:
    def __init__(self):
        # The unique id for each loop, this just increments by one for every loop
        # We don't have to worry about integer overflow (Thank you python for once)
        self.loop_id = 0
        # The loop stack
        self.loop_stack = []

    def generate_open_loop_asm(self):
        # Generate instructions
        out = f"""
    .loop_start{self.loop_id}:
        cmp byte [r12], 0
        je .loop_end{self.loop_id}"""

        # Update state
        self.loop_stack.append(self.loop_id)
        self.loop_id += 1

        return out

    def generate_close_loop_asm(self):
        # Update the state
        loop_id = self.loop_stack.pop()

        # generate instructions
        out = f"""
        jmp .loop_start{loop_id}
    .loop_end{loop_id}:"""
        return out


# --------------------------------------------------------------
# Main logic, translates brainfuck text to assembly instructions
def create_body(instructions):
    body = ""

    loop_tracker = LoopTracker()

    for instruction in instructions:
        match instruction:
            case "+":
                body += ASM_BFADD
            case "-":
                body += ASM_BFSUB
            case ">":
                body += ASM_BFRIGHT
            case "<":
                body += ASM_BFLEFT
            case ".":
                body += ASM_BFDOT
            case ",":
                body += ASM_BFCOMMA
            case "[":
                body += loop_tracker.generate_open_loop_asm()
            case "]":
                body += loop_tracker.generate_close_loop_asm()

    return body


# -----------------------------------------------
def main():
    parser = ArgumentParser(
        # prog='bfc',
        description="A brainfuck compiler"
    )
    parser.add_argument("filename", help="The file path to the target")
    parser.add_argument(
        "-o",
        "--output",
        help="The file path of the compiled executable, defaults to ./bf.out",
        default="./bf.out",
    )
    parser.add_argument(
        "-c",
        "--obj",
        help="Also output the object file",
        action="store_true",
    )
    parser.add_argument(
        "-s",
        "--assembly",
        help="Also ouput the assembly instructions",
        action="store_true",
    )
    parser.add_argument(
        "-f",
        "--function",
        help="The symbol for the function your bf code defines",
        default="_start",
    )  # NOTE: Instead, we could take a list of files and for each file create a symbol, rn you have to ar bf*.o to make multiple functions usable...
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    args = parser.parse_args()

    with open(args.filename, "r") as file:
        content = file.read()

    # This creates the final file with the instructions that will be assembled by NASM
    asm_body = create_body(content)

    instructions = (
        f"global {args.function}\n"
        + ASM_BF_HEADER  # Global variables and read_byte function
        + f"\n{args.function}:\n"  # Our function label
        + "lea r12, [rel bf_tape]\n"  # Mandatory Initialization, set bf cursor to beginning of tape
        + asm_body  # The actual bf code compiled into asm instructions
        + (
            ASM_BF_EXECUTABLE_RETURN if args.function == "_start" else ASM_BF_RETURN
        )  # Are we exiting a normal function or a program?
    )

    # Compile instructions
    # NOTE: We are using nasm as a backend
    with (
        open(args.output + ".s", mode="w")
        if args.assembly
        else NamedTemporaryFile(mode="w")
    ) as assembly_file:
        assembly_file.write(instructions)
        assembly_file.flush()

        with (
            open(args.output + ".o", mode="w")
            if args.obj
            else NamedTemporaryFile(mode="w") as obj_file
        ):
            subprocess.run(
                [
                    "nasm",
                    "-felf64",
                    assembly_file.name,
                    "-o",
                    obj_file.name,
                ],
                check=True,
            )

            # Link the .o tempfile to make a full executable
            if args.function == "_start":
                subprocess.run(["ld", obj_file.name, "-o", args.output], check=True)


if __name__ == "__main__":
    main()
