#!/usr/bin/env python3
import subprocess
from argparse import ArgumentParser
from tempfile import NamedTemporaryFile
import re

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

ASM_BF_FUNCTION_DISPATCH = """
    call dispatch
"""


# -------------------- SYMBOL LINKING --------------------


def generate_symbols(function_declarations: list[str]):
    dispatcher = """\
dispatch:
"""
    function_calls = ""
    function_exports = ""

    for func_declaration in function_declarations:
        # TODO: Fix the fucking regex i hate i hate i hate i hate writing regex
        # FUCK REGEX
        # Lets just put it in every programming language and pretend its any good WHAT THE FUCK IS REGEX DUDE
        # (?:) IS THE WORST FUCIINGSYNTAX ON EARTH ITS NOT LIKE WE DONT HAVE ENOUGH PARAENTEHSISOMFGFJHGJDFGHSJDHjk {} <> HEARD ABOUT THEM?? LOCK THE FUCK IN  FUCK YOU REGEX
        # you just have to nest 5 fucking anonymous groups for the most basic task i cant i actually cant i cant believe i fell for the regex propaganda again
        # I FELL FOR TEH REGEX PROPAGANDA AGAIN
        # THIS TOOK LIKE AN HOUR TO WRITE AND IT DOESNT WORK PERFECTLY OMFG
        # WRITING THE PARSER IN C WOULDVE BEEN FASTER UNBELIEVLABLE
        # FUCK REGEX I HATE REGEX SO MUCH
        # I CANT WAIT TO FIX THIS AND MAKE IT WRITE ONLY
        # *breathe*
        # I don't think i've ever written regex and not immediatly regret not parsing it myself it's insane.
        # what to fix: c functions cant start with digits, accept whitespaces other than ' '
        matches = re.findall(
            r"^@(\d+) is (\w+) ((?:(?:u8|u16|u32|u64|\*) ?)*)(?: ?(?:->) (?:u8|u16|u32|u64|\*))?$",
            func_declaration,
        )
        if len(matches) == 0:
            raise SyntaxError(f"Invalid function declaration: {func_declaration}")

        function_bytevalue, function_name, function_args = matches[0]

        if int(function_bytevalue) >= 256:
            raise ValueError(
                f"Invalid function_bytevalue {function_bytevalue} in {function_name}"
            )

        function_exports += f"extern {function_name}\n"

        dispatcher += f"""\
        cmp byte [rel bf_tape], {function_bytevalue}
        je {function_name}_{function_bytevalue}
         """

        function_calls += f"""
        {function_name}_{function_bytevalue}:
        {gen_extern_call(function_name, function_args)}
            ret
    """

    dispatcher += """
    mov rax, 60
    mov rdi, 2 
    syscall
        """

    return (function_exports, dispatcher + function_calls)


u8_registers = ["dil", "sil", "dl", "cl", "r8b", "r9b"]
u16_registers = ["di", "si", "dx", "cx", "r8", "r9"]
u32_registers = ["edi", "esi", "edx", "ecx", "r8d", "r9d"]
u64_registers = ["rdi", "rsi", "rdx", "rcx", "r8", "r9"]


# Generates assembly instructions to load the arguments from the tape,
# calls the function and places the return value on the tape.
#
# The signature is a str of this format "u8 u8 u8 u8"
def gen_extern_call(function_name, args_signature):
    extern_call_asm = ""

    current_arg_offset_in_bftape = 1

    reg_counter = 0
    for arg_type in args_signature.split():
        match arg_type:
            case "u8":
                extern_call_asm += f"""\
mov {u8_registers[reg_counter]}, [rel bf_tape + {current_arg_offset_in_bftape}]
                """
                reg_counter += 1
                current_arg_offset_in_bftape += 1

            case "u32":
                extern_call_asm += f"""\
mov {u32_registers[reg_counter]}, [rel bf_tape + {current_arg_offset_in_bftape}]
                """
                reg_counter += 1
                current_arg_offset_in_bftape += 4

            case "u64":
                extern_call_asm += f"""\
mov {u64_registers[reg_counter]}, [rel bf_tape + {current_arg_offset_in_bftape}]
                """
                reg_counter += 1
                current_arg_offset_in_bftape += 8

            case "*":
                extern_call_asm += f"""\
lea {u64_registers[reg_counter]}, [rel bf_tape]
add {u64_registers[reg_counter]}, [rel bf_tape + {current_arg_offset_in_bftape}]
                """
                reg_counter += 1
                current_arg_offset_in_bftape += 8
            case _:
                print("Unknown parameter type: ", arg_type)
                assert False

    extern_call_asm += "\nxor eax, eax"  # For variadic functions
    extern_call_asm += f"\ncall {function_name} wrt ..plt"
    # TODO: Return values

    return extern_call_asm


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
def parse_brainfuck(instructions: str) -> tuple[str, list[str]]:
    functions_enabled = False

    body = ""

    loop_tracker = LoopTracker()

    functions_to_link: list[str] = []

    for index, instruction in enumerate(instructions):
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
            case "!":
                if functions_enabled:
                    body += ASM_BF_FUNCTION_DISPATCH
            case "@":
                functions_enabled = True
                line = ""
                while instructions[index] != "\n":
                    line += instructions[index]
                    index += 1
                functions_to_link.append(line)

    return (body, functions_to_link)


# -----------------------------------------------
def main():
    parser = ArgumentParser(description="A brainfuck compiler")
    parser.add_argument("filename", help="The file path to the target")
    parser.add_argument(
        "-o",
        "--output",
        help="Specify the file path of the compiled executable, defaults to ./bf.out",
        default="./bf.out",
    )
    parser.add_argument(
        "-l", "--links", nargs="*", type=str, help=".o files to link with", default=[]
    )
    parser.add_argument(
        "-c",
        "--obj",
        help="Output the object file",
        action="store_true",
    )
    parser.add_argument(
        "-s",
        "--assembly",
        help="Ouput the assembly instructions",
        action="store_true",
    )
    parser.add_argument(
        "-a",
        "--only-artifacts",
        help="Stop compilation after -s or -c",
        action="store_true",
    )
    parser.add_argument(
        "--symbol",
        help="Specify the symbol you want to give your bf code, defaults to _start",
        default="_start",
    )  # NOTE: Instead, we could take a list of files and for each file create a symbol, rn you have to ar bf*.o to make multiple functions usable...
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    args = parser.parse_args()

    libc_enabled = args.symbol == "main"

    with open(args.filename, "r") as file:
        content = file.read()

    # This creates the instructions that represent our bf code.
    asm_body, functions_to_link = parse_brainfuck(content)

    if len(functions_to_link) == 0:
        # Without functions
        instructions = (
            f"global {args.symbol}\n"
            + ASM_BF_HEADER  # Global variables and read_byte function
            + f"{args.symbol}:\n"  # Our symbol for the code
            + "    lea r12, [rel bf_tape]\n"  # Mandatory Initialization, set bf cursor to beginning of tape
            + asm_body  # The actual bf code compiled into asm instructions
            + (
                ASM_BF_RETURN if libc_enabled else ASM_BF_EXECUTABLE_RETURN
            )  # *programs that don't use libc need to manually syscall exit
        )
    else:
        # With functions
        func_exports, dispatcher = generate_symbols(functions_to_link)
        instructions = (
            f"global {args.symbol}\n"
            + func_exports
            + ASM_BF_HEADER
            + dispatcher
            + f"{args.symbol}:\n"
            + "    lea r12, [rel bf_tape]\n"  # Mandatory Initialization, set bf cursor to beginning of tape
            + asm_body
            + (
                ASM_BF_RETURN if libc_enabled else ASM_BF_EXECUTABLE_RETURN
            )  # *programs that don't use libc need to manually syscall exit
        )

    # Compile instructions
    # NOTE: We are using nasm as a backend
    with (
        open(args.output + ".nasm", mode="w")
        if args.assembly
        else NamedTemporaryFile(mode="w")
    ) as assembly_file:
        assembly_file.write(instructions)
        assembly_file.flush()

        if args.assembly and args.only_artifacts:
            print("Aborting compilation after generating .nasm file")
            return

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

            if args.obj and args.only_artifacts:
                print("Aborting compilation after generating .o file")
                return

            # Link the .o file to make a full executable
            # Use GCC if we're linking with libc, ld otherwise
            if libc_enabled:
                subprocess.run(
                    [
                        "gcc",
                        obj_file.name,
                        *args.links,
                        "-o",
                        args.output,
                    ],
                    check=False,
                )
            else:
                subprocess.run(
                    ["ld", obj_file.name, *args.links, "-o", args.output], check=False
                )


if __name__ == "__main__":
    main()
