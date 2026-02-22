# 8-Bit CPU Emulator

This is a simple Python project implementing an 8-bit CPU emulator for a Computer Architecture and Organization course. The emulator features basic components and supports a handful of instructions to demonstrate the fetch-decode-execute cycle.

## Features

- Two 8-bit registers: `A` and `B`
- 256-byte main memory
- Program counter (`PC`)
- Instruction execution cycle (fetch, decode, execute)
- Supported opcodes:
  - `LOAD A, immediate` (0x01)
  - `LOAD B, immediate` (0x02)
  - `ADD A, B` (0x03)
  - `SUB A, B` (0x04)
  - `PRINT A` (0x05)
  - `HALT` (0xFF)

## Files

- `cpu.py`: Contains the `CPU` class with registers, memory, instruction implementation, and built-in runtime tracing (fetch/decode/execute logging).
- `main.py`: Includes an assembler helper, a sample assembly-style program, and code to load and run the CPU.
- `README.md`: This file.

## Usage

```bash
python main.py
```

The emulator will print each instruction as it is executed, show register updates and outputs, and finally report when the CPU halts.

## Assembly

`main.py` includes a simple `assemble` function that converts human-readable lines such as:

```
LOAD A 10
LOAD B 20
ADD
PRINT
HALT
```

into machine code bytes that the `CPU` class understands. You can modify the `source_program` list in `main.py` or write your own programs to experiment.

## Extending

You can extend the emulator by adding new instructions, implementing memory addressing modes, or adding I/O capabilities.
