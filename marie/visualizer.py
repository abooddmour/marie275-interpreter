"""Turn one run of a program into a self-contained animated HTML page.

    python -m marie.visualizer program.mas --input 6 7 -o run.html

The page is built from the real interpreter: the Executor below is the same
one used by the command line, and every step it takes is recorded.
"""

import argparse
import json
import sys
from pathlib import Path

from marie.cli import check_input_values, read_source
from marie.errors import MarieError
from marie.executor import Executor
from marie.io_handler import IOHandler
from marie.isa import INSTRUCTIONS
from marie.loader import load_program
from marie.machine import Instruction, Machine
from marie.parser import _LINE_END, parse_program

TEMPLATE = Path(__file__).with_name("visualizer.html")
MAX_FRAMES = 3000     # keeps the page small for long or endless programs


class _Recorder(IOHandler):
    """An IOHandler that keeps what would have been printed."""

    def __init__(self, inputs):
        super().__init__(inputs)
        self.frames = []
        self.output = []
        self.machine = None

    def write_output(self, value):
        self.output.append(value)

    def write_trace(self, address, instr, ac):
        frame = {"at": address, "ac": ac, "pc": self.machine.pc,
                 "out": len(self.output)}
        if instr.name in ("Store", "StoreI"):
            target = instr.operand
            if instr.name == "StoreI":
                target = self.machine.read(instr.operand)
            frame["write"] = [target, ac]
        self.frames.append(frame)


def _cell(word):
    if isinstance(word, Instruction):
        text = word.name if word.text is None else f"{word.name} {word.text}"
        return {"code": text, "op": word.name}
    return {"value": word}


def record(source, inputs):
    """Run the program and return everything the page needs."""
    machine = Machine()
    recorder = _Recorder(inputs)
    recorder.machine = machine
    data = {"source": _LINE_END.split(source.rstrip("\r\n")), "inputs": inputs,
            "memory": [], "symbols": {}, "error": None, "cut": False,
            "meanings": {s.name: s.meaning for s in INSTRUCTIONS.values()}}
    try:
        lines = parse_program(source)
        data["symbols"] = load_program(lines, machine)
        data["memory"] = [dict(_cell(machine.read(a)), at=a, line=line)
                          for a, line in machine.source_lines.items()]
        executor = Executor(machine, recorder)
        while not executor.halted:
            if len(recorder.frames) >= MAX_FRAMES:
                data["cut"] = True
                break
            executor.step()
    except MarieError as error:
        data["error"] = {"line": error.line, "text": str(error)}
    data["frames"] = recorder.frames
    data["output"] = recorder.output
    return data


def render(data, title):
    # "<" is escaped so that nothing in a program can close the script tag.
    payload = json.dumps(data).replace("<", "\\u003c")
    safe_title = title.replace("&", "&amp;").replace("<", "&lt;")
    page = TEMPLATE.read_text(encoding="utf-8")
    return page.replace("__TITLE__", safe_title).replace("__DATA__", payload)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m marie.visualizer",
                                     description="Animate a MARIE275 program.")
    parser.add_argument("program")
    parser.add_argument("--input", nargs="*", default=[], metavar="N")
    parser.add_argument("-o", "--out", default="run.html")
    args = parser.parse_args(argv)
    try:
        data = record(read_source(args.program), check_input_values(args.input))
    except MarieError as error:
        print(error, file=sys.stderr)
        return 1
    Path(args.out).write_text(render(data, Path(args.program).name), encoding="utf-8")
    print(f"wrote {args.out} ({len(data['frames'])} steps)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
