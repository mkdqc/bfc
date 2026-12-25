#!/usr/bin/env python3
import subprocess
from argparse import ArgumentParser
from tempfile import NamedTemporaryFile

# ---------------------------------------------------------------
# Static instructions, these can be translated statelessly into linux x86_64 assembly
ASM_BF_HEADER = """\
global _start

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

_start:
    lea r12, [rel bf_tape]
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

ASM_BF_BOTTOM = """

    mov rax, 60 ; exit syscall
    xor rdi, rdi ; return 0
    syscall
"""


# -------------------- LOOP HANDLING --------------------
# Loop instructions cannot be compiled statelessly, we have to keep track of a loop stack. We also need a unique id for each loop in order to use jmp instructions
class LoopTracker:
    def __init__(self):
        # The unique id for each loop, this just increments by one for every loop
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
        help="Only compile an object file",
        action="store_true",
    )
    parser.add_argument(
        "-s",
        "--assembly",
        help="Only generate a nasm-ready assembly file",
        action="store_true",
    )
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    args = parser.parse_args()

    with open(args.filename, "r") as file:
        content = file.read()

    # This creates the final file with the instructions that will be assembled by NASM
    asm_body = create_body(content)
    instructions = ASM_BF_HEADER + asm_body + ASM_BF_BOTTOM

    # Compile instructions
    # NOTE: We are using nasm as a backend
    if args.assembly:  # Then only generate assembly
        with open(args.output + ".s", mode="w") as assembly_out_file:
            assembly_out_file.write(instructions)
    else:
        with NamedTemporaryFile(mode="w") as instructions_tmp_file:
            instructions_tmp_file.write(instructions)
            instructions_tmp_file.flush()

            if args.obj or args.no_entry:  # Then don't link
                with open(args.output, mode="w") as obj_out_file:
                    # Build the .o file  as a real file
                    subprocess.run(
                        [
                            "nasm",
                            "-felf64",
                            instructions_tmp_file.name,
                            "-o",
                            obj_out_file.name,
                        ],
                        check=True,
                    )

            else:
                with NamedTemporaryFile() as obj_out_file:
                    # Build the .o file  as a tempfile
                    subprocess.run(
                        [
                            "nasm",
                            "-felf64",
                            instructions_tmp_file.name,
                            "-o",
                            obj_out_file.name,
                        ],
                        check=True,
                    )
                    # Link the .o tempfile to make a full executable
                    subprocess.run(
                        ["ld", obj_out_file.name, "-o", args.output], check=True
                    )


if __name__ == "__main__":
    main()
