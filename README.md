# MARIE275 Interpreter

A Python interpreter for **MARIE275**: the MARIE machine plus `Mult`, `Div`, `And`, `Or`, `Not`
and the pointer instructions `LoadI`, `StoreI`, `AddI`. Standard library only, Python 3.10+.

![The visualizer running a multiplication loop](docs/demo/visualizer.png)

## Quick start

```
python interpreter.py tests/test_cases/test1.mas --input 6 7            # prints 13
python interpreter.py tests/test_cases/test1.mas --input 6 7 --trace    # with a trace
python -m marie.visualizer tests/test_cases/test2.mas --input 6 7 -o run.html
```

The last command writes one self-contained page that replays the run: fetch, advance,
execute, the 16 bits of AC, memory writes and output. Open it in any browser
(Space plays, arrow keys step). A ready example is in `docs/demo/multiply.html`.

## Command line

| Option | Meaning |
|---|---|
| `program.mas` | the program to run |
| `--input N ...` | values for `Input`, in order, each from -32768 to 32767 |
| `--trace` | after each instruction print address, instruction and AC on standard error |

- Standard output holds only the values printed by `Output`.
- An error is one line on standard error: `Error (line N): message`. Line 0 means no source
  line is involved (bad `--input` value, unreadable file).
- Exit codes: `0` halted, `1` MARIE275 error, `2` wrong command-line usage.

## How it works

```mermaid
flowchart LR
    F[".mas file"] --> P["parser.py<br>lines"]
    P --> L["loader.py<br>two passes"]
    L --> M[("machine.py<br>4096 words, AC, PC")]
    M <--> E["executor.py<br>fetch, decode, execute"]
    E --> A["alu.py<br>16-bit maths"]
    E --> IO["io_handler.py<br>Input, Output, trace"]
    I["isa.py<br>instruction table"] -.-> L
```

Details and design decisions: [docs/design-notes.md](docs/design-notes.md).
Full report: [docs/report.pdf](docs/report.pdf).

## Tests

```
python tests/run_tests.py              # 17 MARIE275 programs, compared with expected output
python -m unittest discover -s tests -t .   # unit tests: ALU, error table, CLI, visualizer
```

## Project layout

```
interpreter.py       entry point (also: python -m marie)
marie/               the interpreter package
tests/test_*.py      unit tests
tests/test_cases/    test1 .. test17 with expected output
docs/                design notes, report, demo
```

## License

Copyright © 2026 ABDEL RAHMAN WASFI FAWWAZ ALDHMOUR. All rights reserved. See [LICENSE](LICENSE).
