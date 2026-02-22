# 8-Bit CPU Emulator

> A college project that simulates the core behavior of an 8-bit CPU in Python — including registers, a flags register, memory, an instruction set with branching, and a text-based assembler.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Instruction Set (ISA)](#instruction-set-isa)
4. [Flags Register](#flags-register)
5. [How the Assembler Works](#how-the-assembler-works)
6. [Project Structure](#project-structure)
7. [How to Run](#how-to-run)
8. [Sample Program Walkthrough](#sample-program-walkthrough)
9. [Writing Your Own Programs](#writing-your-own-programs)
10. [Extending the Emulator](#extending-the-emulator)

---

## Project Overview

This project emulates a simplified **8-bit CPU** — the same fundamental concept behind early microprocessors like the Intel 8080 or MOS 6502. Instead of real silicon, the CPU is modelled in Python as a class that:

- Holds **registers** (named storage locations for data), clamped to 8 bits (0–255)
- Has a **flags register** (`zero_flag`, `carry_flag`) updated after every arithmetic operation
- Has access to a **256-byte memory array** (a full 8-bit address space)
- Executes instructions one-by-one via a **fetch-decode-execute cycle**
- Supports **branching** (`JMP`, `JZ`) enabling real loops and conditionals

A built-in **assembler** converts human-readable assembly programs (e.g. `LOAD A 10`, `JZ 0x0A`) into machine code bytes.

---

## Architecture

```
┌──────────────────────────────────────────────────┐
│                      CPU                         │
│                                                  │
│   Registers              Memory (256 bytes)       │
│  ┌──────────┐           ┌────────────────────┐   │
│  │  A = 0x00│           │ 0x00 │ 0x01 │ 0x02 │   │
│  │  B = 0x00│           │ 0x01 │ 0x03 │ 0xFF │   │
│  └──────────┘           └────────────────────┘   │
│                                                  │
│   Program Counter (PC)                           │
│  ┌──────────┐                                    │
│  │ PC= 0x00 │  ──► points to next instruction    │
│  └──────────┘                                    │
│                                                  │
│   Flags Register                                 │
│  ┌─────────────────────────────────────────┐     │
│  │ zero_flag  = False  (result was zero)   │     │
│  │ carry_flag = False  (overflow/borrow)   │     │
│  └─────────────────────────────────────────┘     │
│                                                  │
│          Fetch → Decode → Execute loop           │
└──────────────────────────────────────────────────┘
```

### Components

| Component | Description |
|---|---|
| **Register A** | 8-bit general-purpose register. All arithmetic results land here. Values clamped to 0–255. |
| **Register B** | 8-bit second general-purpose register. Used as the operand for ADD/SUB. Values clamped to 0–255. |
| **Program Counter (PC)** | Tracks which memory address the CPU reads next. Auto-increments after each byte. |
| **zero_flag** | `True` when the last ADD or SUB result equals exactly `0`. Used by `JZ`. |
| **carry_flag** | `True` when ADD overflows past 255, or SUB borrows (goes negative). |
| **Memory** | 256 bytes (addresses `0x00–0xFF`). Stores the loaded program. |
| **Running flag** | Internal boolean. Set to `False` by HALT to stop execution. |

### Fetch-Decode-Execute Cycle

```
1. FETCH   — Read byte at memory[PC]; increment PC
2. DECODE  — Look up what opcode that byte represents
3. EXECUTE — Perform the action; update registers / flags / PC as needed
```

---

## Instruction Set (ISA)

The emulator supports **8 instructions**:

| Mnemonic | Opcode | Operand | Description |
|---|---|---|---|
| `LOAD A <value>` | `0x01` | 1 byte | Load 8-bit value into register A (clamped to 0–255) |
| `LOAD B <value>` | `0x02` | 1 byte | Load 8-bit value into register B (clamped to 0–255) |
| `ADD` | `0x03` | none | A = A + B · updates `zero_flag`, `carry_flag` |
| `SUB` | `0x04` | none | A = A − B · updates `zero_flag`, `carry_flag` |
| `PRINT` | `0x05` | none | Print the decimal value of register A |
| `JMP <addr>` | `0x06` | 1 byte | Unconditional jump — set PC = addr |
| `JZ  <addr>` | `0x07` | 1 byte | Jump if `zero_flag` is True — set PC = addr |
| `HALT` | `0xFF` | none | Stop CPU execution |

### Machine Code Example

`LOAD A 10` → two bytes:

```
Address  Byte    Meaning
0x00     0x01    opcode: LOAD A
0x01     0x0A    immediate value: 10
```

`JZ 0x0A` → two bytes:

```
Address  Byte    Meaning
0x06     0x07    opcode: JZ
0x07     0x0A    jump target address: 0x0A
```

---

## Flags Register

The CPU maintains two flags that are updated after every `ADD` or `SUB` instruction:

### `zero_flag`
Set to `True` when the 8-bit result equals **exactly 0**.

```
A = 1, B = 1
SUB  →  A = 0   →  zero_flag = True   ✓
SUB  →  A = 255 →  zero_flag = False  (wraps, not zero)
```

Used by `JZ` for **conditional branching and loop termination**.

### `carry_flag`
Set to `True` when arithmetic doesn't fit cleanly in 8 bits:

| Operation | When set |
|---|---|
| `ADD` | Result > 255 (overflow) |
| `SUB` | Result < 0 (borrow / underflow) |

```
A = 200, B = 100
ADD  →  raw = 300  →  carry_flag = True, A = 44 (300 & 0xFF)
```

---

## How the Assembler Works

The assembler in `main.py` converts a **list of assembly strings → list of machine-code bytes**.

```
Input:  ["LOAD A 3", "SUB", "JZ 0x0A", "JMP 0x04", "HALT"]
            │
            ▼
    Split each line into tokens, skip comments (#)
    Look up opcode map, append operand bytes for LOAD / JMP / JZ
            │
            ▼
Output: [0x01, 0x03, 0x04, 0x07, 0x0A, 0x06, 0x04, 0xFF]
```

### Comment support

Lines starting with `#` are ignored:

```python
"# This is a comment"
"LOAD A 5"   # only this is assembled
```

### Address operands

`JMP` and `JZ` accept addresses as **decimal or hex** (with `0x` prefix):

```python
"JMP 0x04"  # hex — preferred for clarity
"JZ  10"    # decimal — also valid
```

---

## Project Structure

```
8-bit-cpu-emulator-main/
│
├── cpu.py      ← CPU class: registers, flags, memory, fetch-decode-execute
├── main.py     ← Assembler + demo program entry point
└── README.md   ← This documentation
```

### `cpu.py` — The CPU Engine

| Method | Description |
|---|---|
| `__init__(memory_size=256)` | Sets up registers A/B, PC, zero_flag, carry_flag, memory |
| `load_program(program)` | Copies byte list into memory at address 0, sets PC=0 |
| `_fetch()` | Read byte at PC, increment PC |
| `_update_flags(raw_result)` | Apply `& 0xFF` mask; set zero_flag and carry_flag |
| `execute()` | Fetch + decode + execute one instruction, print trace |
| `run()` | Loop calling `execute()` until HALT |

### `main.py` — Assembler & Entry Point

| Item | Description |
|---|---|
| `assemble(lines)` | Converts list of strings → byte list |
| `source_program` | The demo assembly program (edit to write your own!) |
| `__main__` block | Prints assembled bytes, then runs the CPU |

---

## How to Run

### Prerequisites

- Python **3.6 or later** (tested on Python 3.14)
- No third-party libraries required

### Steps

```bash
# Navigate to the project folder
cd path/to/8-bit-cpu-emulator-main

# Run the emulator
python main.py
```

### Expected Output

```
Assembled machine code:
  [0x00] 0x01
  [0x01] 0x03
  [0x02] 0x02
  [0x03] 0x01
  [0x04] 0x04
  [0x05] 0x05
  [0x06] 0x07
  [0x07] 0x0a
  [0x08] 0x06
  [0x09] 0x04
  [0x0a] 0xff

Starting CPU execution
----------------------------------------
PC=0x00: LOAD A        → A changed 0x00 -> 0x03
PC=0x02: LOAD B        → B changed 0x00 -> 0x01
PC=0x04: SUB           → A = 0x03 - 0x01 = 0x02 | zero_flag=False
PC=0x05: PRINT         → [OUTPUT] A = 2
PC=0x06: JZ            → zero_flag clear — no jump
PC=0x08: JMP           → JMP to 0x04
PC=0x04: SUB           → A = 0x02 - 0x01 = 0x01 | zero_flag=False
PC=0x05: PRINT         → [OUTPUT] A = 1
PC=0x06: JZ            → zero_flag clear — no jump
PC=0x08: JMP           → JMP to 0x04
PC=0x04: SUB           → A = 0x01 - 0x01 = 0x00 | zero_flag=True
PC=0x05: PRINT         → [OUTPUT] A = 0
PC=0x06: JZ            → zero_flag SET — jumping to 0x0a
PC=0x0a: HALT          → HALT encountered, stopping execution
----------------------------------------
CPU stopped
```

---

## Sample Program Walkthrough

The default demo is a **countdown loop from 3 to 0**:

```
LOAD A 3      # A = 3 (starting value)
LOAD B 1      # B = 1 (decrement step)
SUB           # A = A - B  ← loop top (address 0x04)
PRINT         # print A
JZ  0x0A      # if zero_flag set → jump to HALT
JMP 0x04      # else → jump back to SUB
HALT          # address 0x0A
```

### Memory layout

| Address | Byte | Meaning |
|---|---|---|
| `0x00` | `0x01` | LOAD A |
| `0x01` | `0x03` | …value 3 |
| `0x02` | `0x02` | LOAD B |
| `0x03` | `0x01` | …value 1 |
| `0x04` | `0x04` | SUB ← **loop top** |
| `0x05` | `0x05` | PRINT |
| `0x06` | `0x07` | JZ |
| `0x07` | `0x0A` | …target 0x0A |
| `0x08` | `0x06` | JMP |
| `0x09` | `0x04` | …target 0x04 |
| `0x0A` | `0xFF` | HALT |

### Step-by-step trace

| Iteration | A before | Instruction | A after | zero_flag | Action |
|---|---|---|---|---|---|
| 1 | 3 | SUB | **2** | False | JZ skipped → JMP back |
| 2 | 2 | SUB | **1** | False | JZ skipped → JMP back |
| 3 | 1 | SUB | **0** | **True** | JZ fires → HALT |

---

## Writing Your Own Programs

Edit the `source_program` list in `main.py`.

### Example: Sum 1 + 2 + 3 + 4 = 10

```python
source_program = [
    "LOAD A 0",    # accumulator = 0
    "LOAD B 1",    # add 1 → A = 1
    "ADD",
    "LOAD B 2",    # add 2 → A = 3
    "ADD",
    "LOAD B 3",    # add 3 → A = 6
    "ADD",
    "LOAD B 4",    # add 4 → A = 10
    "ADD",
    "PRINT",       # Output: 10
    "HALT",
]
```

### Rules

1. Every program **must end with `HALT`**.
2. `LOAD` needs a register (`A` or `B`) and a value (0–255). Values > 255 are automatically clamped.
3. `JMP` and `JZ` take a **byte address** (decimal or `0x`-prefixed hex).
4. `ADD`, `SUB`, `PRINT`, `HALT` take **no operands**.
5. Lines starting with `#` are comments.
6. Manually count byte addresses when using `JMP`/`JZ` — each `LOAD` takes 2 bytes; others take 1 byte.

---

## Extending the Emulator

| Feature | What to change |
|---|---|
| **`MUL` instruction** | Add opcode in `OPCODES` + `execute()` + `op_map`; set `A = (A * B) & 0xFF` |
| **`AND`, `OR`, `XOR`** | Bitwise logic: `A = (A & B) & 0xFF` etc. |
| **`JC` (jump if carry)** | Like `JZ` but check `self.carry_flag` |
| **More registers (C, D)** | Add `self.C`, `self.D` in `__init__` + new LOAD opcodes |
| **Stack (PUSH/POP)** | Add `self.stack = []` and stack pointer |
| **Load program from file** | Replace `source_program` with `open("program.asm").readlines()` |
| **GUI / visualiser** | Use `tkinter` to show registers, flags, and memory live |

---

*Built as a college Computer Architecture project — demonstrating fetch-decode-execute cycles, 8-bit registers, a flags register, branching, and assembly language in ~150 lines of Python.*
