"""MARIE275 interpreter.

A program travels through the package in this order:

    cli.py         command line, file reading, error reporting
    parser.py      stage 1: source text -> parsed lines
    loader.py      stage 2: two passes, symbol table, words into memory
    machine.py     stage 3: memory (4096 words), AC and PC
    executor.py    stage 4: fetch - decode - execute
    io_handler.py  stage 5: Input, Output and the trace

Shared by several stages:

    isa.py         the instruction set, defined once
    alu.py         16-bit two's-complement arithmetic and logic
    errors.py      the one error type
"""

__version__ = "2.0.0"
