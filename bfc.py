#!/usr/bin/env python3
import subprocess
from argparse import ArgumentParser
from tempfile import NamedTemporaryFile
from dataclasses import dataclass
import re

# ---------------------------------------------------------------
# Static instructions, these can be translated statelessly into linux x86_64 assembly


ASM_BFADD = """\
    inc [r12]
"""

ASM_BFSUB = """\
    dec [r12]
"""

ASM_BFLEFT = """\
    dec r12

"""

ASM_BFRIGHT = """\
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
    mov rdi, [r12]
    syscall
"""

ASM_BF_RETURN = """
    mov rax, [r12]
    ret
"""

FUNCTION_DISPATCHER_NAME = "function_dispatcher"
ASM_BF_FUNCTION_DISPATCH = f"""
    call {FUNCTION_DISPATCHER_NAME}

"""


# ---------------- ASSEMBLY HEADER ---------------
#
# Allocates the tape and defines a read_byte function
# read_byte_enabled should only be false if the program never uses "."
# TODO: Possible slight disk usage improvement: Every brainfuck .o file includes its own copy of .read_byte, but it could be shared
def gen_header_asm(tape_length_bytes: int, read_byte_enabled: bool):
    return f"""\
global bf_tape

section .data
    bf_tape times {tape_length_bytes} db 0 ; Our memory tape, preallocated with {tape_length_bytes} bytes, preinitialized to all 0's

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


# -------------------- SYMBOL LINKING --------------------


# Returns (function_exports, function_dispatcher)
def gen_exports_and_functions(function_declarations: list[str]):
    dispatcher = f"{FUNCTION_DISPATCHER_NAME}:"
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
            r"^@(\d+) is (\w+) ((?:(?:u8|u16|u32|u64|\*) ?)*)(?: ?(?:->) (u8|u16|u32|u64|\*))?$",  # i'll definitely remember what this means tomorrow
            func_declaration,
        )
        if len(matches) == 0:
            raise SyntaxError(
                f"Invalid function declaration: {func_declaration}\n"
                + "\t@<byte_value> is <function_name> <args> -> <return_t>\n"
                + "'\t (-> return_t) is optional. and should be left out for void functions\n"
            )

        func_bytevalue, func_name, func_args_types, func_return_t = matches[0]

        if int(func_bytevalue) >= 256:
            raise ValueError(
                f"Invalid function_bytevalue {func_bytevalue} in {func_name}\n"
                + "Your byte value should be a number from 0 up to and including 255"
            )

        function_exports += f"extern {func_name}\n"

        dispatcher += f"""
    cmp byte [rel bf_tape], {func_bytevalue}
    je {func_name}_{func_bytevalue}
"""

        function_calls += f"""
    {func_name}_{func_bytevalue}:
{gen_extern_call_asm(func_name, func_args_types, func_return_t)}
        ret
"""

    dispatcher += """
    mov rax, 60
    mov rdi, 2 
    syscall
"""

    return (function_exports + "\n", dispatcher + function_calls)


# -------------------- CALLING SYMBOLS --------------------
abi_param_registers = {
    1: ["dil", "sil", "dl", "cl", "r8b", "r9b"],
    2: ["di", "si", "dx", "cx", "r8", "r9"],
    4: ["edi", "esi", "edx", "ecx", "r8d", "r9d"],
    8: ["rdi", "rsi", "rdx", "rcx", "r8", "r9"],
}
abi_return_register = {1: "al", 2: "ax", 4: "eax", 8: "rax"}

POINTER_SIZE = 8


def get_type_width(arg_t: str):
    if arg_t in ["u8", "u16", "u32", "u64"]:
        return int(arg_t[1:]) // 8
    if arg_t == "*":
        return POINTER_SIZE
    raise TypeError("Unknown brainfuck abi type: ", arg_t)


# Generates assembly instructions to load the arguments from the tape,
# then calls the function and TODO: places the return value on the tape where the cursor is.
#
# Valid args are u8 to u64 and *
# The signature is a str of this format "u8 * u32 u8"
def gen_extern_call_asm(function_name, args_t, return_t):

    extern_call_asm = ""

    # Skip the first byte since its used for the function_bytevalue
    current_arg_offset_in_bftape = 1

    reg_counter = 0  # How far along the registers array we are
    for arg_type in args_t.split():
        match arg_type:
            case "u8" | "u16" | "u32" | "u64":
                arg_t_width = get_type_width(arg_type)
                extern_call_asm += f"""\
        mov {abi_param_registers[arg_t_width][reg_counter]}, [rel bf_tape + {current_arg_offset_in_bftape}]
"""
                reg_counter += 1
                current_arg_offset_in_bftape += arg_t_width
            case "*":
                extern_call_asm += f"""\
        lea {abi_param_registers[POINTER_SIZE][reg_counter]}, [rel bf_tape]
        add {abi_param_registers[POINTER_SIZE][reg_counter]}, [rel bf_tape + {current_arg_offset_in_bftape}]
"""
                reg_counter += 1
                current_arg_offset_in_bftape += POINTER_SIZE
            case _:
                print("Unknown parameter type: ", arg_type)
                assert False

    # Generate Function call
    extern_call_asm += f"""
        xor eax, eax ; For variadic functions
        call {function_name} wrt ..plt
"""
    # Generate return if function is not void
    if return_t != "":
        extern_call_asm += f"mov [r12], {abi_return_register[get_type_width(return_t)]}"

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
        je .loop_end{self.loop_id}
"""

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
    .loop_end{loop_id}:
"""
        return out


# --------------------------------------------------------------
def valid_brainfuck_characters(functions_enabled: bool) -> str:
    return "+-><.,[]@" + ("!" if functions_enabled else "")


# Returns None if EOF
def find_next_instr_index(
    instructions: str, functions_enabled: bool, start_index: int = 0
) -> int | None:
    for char_index in range(start_index, len(instructions)):
        if instructions[char_index] in valid_brainfuck_characters(functions_enabled):
            return char_index

    return None


def what_is_next_instr(
    instructions: str, functions_enabled: bool, start_index: int = 0
) -> str | None:
    index = find_next_instr_index(instructions, functions_enabled, start_index)
    if index == None:
        return None

    return instructions[index]


@dataclass
class ParsedBrainfuck:
    body: str
    exported_funcs: list[str]
    read_enabled: bool  # the , character requires an extra function in the .o file. We won't include it if we don't need it

    def as_tuple(self):
        return (self.body, self.exported_funcs, self.read_enabled)


# Main logic, translates brainfuck text to assembly instructions
def parse_brainfuck(instructions: str, raw: bool) -> ParsedBrainfuck:
    functions_enabled = False
    dot_enabled = False

    body = ""

    loop_tracker = LoopTracker()

    functions_to_link: list[str] = []

    if raw:
        # Wow i love whoever walrus is, just met him
        index = -1
        while (
            index := find_next_instr_index(instructions, functions_enabled, index + 1)
        ) is not None:
            match instructions[index]:
                case "+":
                    body += ASM_BFADD
                case "-":
                    body += ASM_BFSUB
                case ".":
                    dot_enabled = True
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
    else:
        in_a_row_cumulated_displacement = 0
        index = -1
        while (
            index := find_next_instr_index(instructions, functions_enabled, index + 1)
        ) is not None:
            instruction = instructions[index]
            print("walrus index: ", instruction)
            match instruction:
                case "+" | "-":
                    in_a_row_cumulated_displacement += 1 if instruction == "+" else -1

                    # Look ahead to see if there are any more related instructions
                    # I'm just now realizing how inneficient this is,, peace & love <3
                    next_instr = what_is_next_instr(
                        instructions, functions_enabled, index + 1
                    )

                    if next_instr != None and next_instr not in "+-":
                        if in_a_row_cumulated_displacement != 0:
                            body += f"\t{'add' if in_a_row_cumulated_displacement > 0 else 'sub'} [r12], {abs(in_a_row_cumulated_displacement)}\n"
                        in_a_row_cumulated_displacement = 0

                case ">" | "<":
                    in_a_row_cumulated_displacement += 1 if instruction == ">" else -1

                    next_instr = what_is_next_instr(
                        instructions, functions_enabled, index + 1
                    )

                    if next_instr == None or next_instr not in "><":
                        if in_a_row_cumulated_displacement != 0:
                            body += f"\t{'add' if in_a_row_cumulated_displacement > 0 else 'sub'} r12, {abs(in_a_row_cumulated_displacement)}\n"
                        in_a_row_cumulated_displacement = 0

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

    return ParsedBrainfuck(body, functions_to_link, dot_enabled)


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
    parser.add_argument(
        "-r",
        "--raw",
        help="Disable compression of sequential +/- >/< instructions",
        action="store_true",
        default=False,
    )
    parser.add_argument("--version", action="version", version="%(prog)s 0.3.0")
    args = parser.parse_args()

    libc_enabled = args.symbol == "main"

    with open(args.filename, "r") as file:
        content = file.read()

    # This creates the instructions that represent our bf code.
    asm_body, functions_to_link, read_enabled = parse_brainfuck(
        content, args.raw
    ).as_tuple()

    # With functions
    func_exports, dispatcher = (
        gen_exports_and_functions(functions_to_link)
        if len(functions_to_link) > 0
        else ("", "")
    )

    instructions = (
        f"global {args.symbol}\n\n"
        + func_exports  # If any
        + gen_header_asm(4096, read_enabled)
        + dispatcher  # If any
        + f"{args.symbol}:\n\n"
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
