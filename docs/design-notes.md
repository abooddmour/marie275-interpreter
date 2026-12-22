# Design notes

## Stages

```
.mas text --parser--> source lines --loader--> memory + symbol table --executor--> output
```

| Module | Responsibility |
|---|---|
| `parser.py` | strips comments, splits lines into `SourceLine(number, label, mnemonic, operand)` |
| `loader.py` | pass 1: addresses, symbol table, shape checks. Pass 2: operands to addresses, write words |
| `machine.py` | memory, AC, PC, the `Instruction` type |
| `executor.py` | fetch, advance PC, execute; one handler per instruction |
| `alu.py` | pure 16-bit functions with no machine state |
| `isa.py` | the instruction set, written once and used by the loader |
| `numbers.py` | decimal parsing shared by `Dec` and `--input` |
| `io_handler.py` | `Input`, `Output`, `--trace` |
| `cli.py` | arguments, file reading, error reporting, exit codes |
| `visualizer.py` | records a run through the same executor and renders it as HTML |

Two passes are needed because a label can be used before the line that defines it.

## Memory

- A Python list of 4096 entries, `machine.memory[0x000 .. 0xFFF]`.
- Each entry is either an `Instruction` or a Python `int` (a 16-bit signed number).
- Unused memory starts as the number `0`.
- `machine.source_lines` maps each loaded address to its source line. It is used
  for the "executing data" error: a data word reports its own line, unused memory
  reports the line of the last instruction that ran.

## Instructions

- Stored as a named tuple `Instruction(name, operand, text, line)`:
  - `name` - canonical name such as `"Add"` (names are case-insensitive in the source)
  - `operand` - the resolved address (or the Skipcond condition), `None` if there is no operand
  - `text` - the operand as written, for the trace
  - `line` - the source line, for error messages
- They are **not** converted to binary. A word is an instruction because it is an
  `Instruction` object. `Store` onto an instruction's address replaces it with a
  number, so running that address later is "executing data".
- Reading an instruction as a number (`Load`, `Add`, ... on an instruction) is an
  error on the line of the instruction doing the reading.

## Registers and numbers

- `machine.ac` and `machine.pc` are plain ints. PC starts at 0.
- Every result goes through `alu.wrap16()`, which keeps the low 16 bits and
  reads them back as two's complement (32767 + 1 -> -32768).
- `Div` rounds toward zero using the absolute values and the sign, not Python's
  `//` (which rounds down). `-32768 / -1` wraps to `-32768`.
- `Not` flips all 16 bits (`~ac`, then wrapped); `And` / `Or` work on the 16-bit patterns.

## Symbol table

- A Python dict `label -> address`, built in pass 1. Labels are case-sensitive.
- When an operand is both a label and a valid hex number (for example `A`), the
  label wins. Otherwise a hex operand is an address and must be at most `FFF`.

## Decisions where the description leaves a choice

- **Skipcond** accepts only the hex values 000, 400 and 800; any other value is a loading error.
- **Step limit**: the 100,001st instruction is not run; the error is reported on its line.
- **Bad `--input` values** and unreadable files are reported as `Error (line 0): ...`.
- **Errors in the trace**: an instruction that fails is not printed in the trace.
- **Bonus pointers**: for `LoadI` / `StoreI` / `AddI` the word at X must be a number
  from 0 to 4095, otherwise "address out of range" on that instruction's line.
- **Exit codes**: 0 on Halt, 1 on any MARIE275 error, 2 on wrong command-line usage
  (argparse).

- **Text encoding**: UTF-8 (with or without BOM) and UTF-16 are accepted; undecodable bytes are
  replaced, so a stray character in a comment does not reject the program.
- **Line numbers** count only real line endings (LF, CRLF, CR).
