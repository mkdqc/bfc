usage: bfc.py [-h] [-o OUTPUT] [-c] [-s] [--version] filename

A brainfuck compiler

positional arguments:
  filename             The file path to the target

options:
  -h, --help           show this help message and exit
  -o, --output OUTPUT  The file path of the compiled executable, defaults to
                       ./bf.out
  -c, --obj            Only compile an object file
  -s, --assembly       Only generate a nasm-ready assembly file
  --version            show program's version number and exit
