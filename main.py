from cpu import CPU


# ---------------------------------------------------------------------------
# Assembler
# ---------------------------------------------------------------------------

def assemble(lines: list[str]) -> list[int]:
    """
    Convert a list of assembly-language strings into machine-code bytes.

    Supported instructions
    ----------------------
    LOAD A <imm>  — load 8-bit immediate into register A
    LOAD B <imm>  — load 8-bit immediate into register B
    ADD           — A = A + B
    SUB           — A = A - B
    PRINT         — print register A
    JMP  <addr>   — unconditional jump to byte address
    JZ   <addr>   — jump to byte address if zero_flag is set
    HALT          — stop execution

    Comment lines starting with '#' are silently ignored.

    Parameters
    ----------
    lines : list of assembly strings (may include comments and blank lines)

    Returns
    -------
    list of ints — the assembled machine-code byte sequence
    """
    # Opcode lookup table
    op_map: dict = {
        'LOAD': {'A': 0x01, 'B': 0x02},
        'ADD':   0x03,
        'SUB':   0x04,
        'PRINT': 0x05,
        'JMP':   0x06,
        'JZ':    0x07,
        'HALT':  0xFF,
    }

    program: list[int] = []

    for raw in lines:
        line = raw.strip()

        # skip blank lines and comments
        if not line or line.startswith('#'):
            continue

        parts = line.split()
        instr = parts[0].upper()

        # ---- LOAD <reg> <imm> ----------------------------------------
        if instr == 'LOAD':
            if len(parts) != 3:
                raise ValueError(f"Bad LOAD syntax: '{raw}'")
            reg = parts[1].upper()
            opcode = op_map['LOAD'].get(reg)
            if opcode is None:
                raise ValueError(f"Unknown register '{reg}' in: '{raw}'")
            imm = int(parts[2], 0) & 0xFF       # clamp to 8 bits here too
            program.append(opcode)
            program.append(imm)

        # ---- JMP / JZ <addr> -----------------------------------------
        elif instr in ('JMP', 'JZ'):
            if len(parts) != 2:
                raise ValueError(f"Bad {instr} syntax: '{raw}'")
            opcode = op_map[instr]
            addr = int(parts[1], 0) & 0xFF       # 8-bit target address
            program.append(opcode)
            program.append(addr)

        # ---- Zero-operand instructions --------------------------------
        else:
            opcode = op_map.get(instr)
            if opcode is None:
                raise ValueError(f"Unknown instruction: '{instr}' in '{raw}'")
            program.append(opcode)

    return program


# ---------------------------------------------------------------------------
# Demo program — countdown loop using JZ
#
# Memory layout after assembly:
#   0x00  LOAD A 3   → [0x01, 0x03]
#   0x02  LOAD B 1   → [0x02, 0x01]
#   0x04  SUB        → [0x04]          ← loop top (jump target for JMP)
#   0x05  PRINT      → [0x05]
#   0x06  JZ  0x0A   → [0x07, 0x0A]   ← if zero, jump to HALT
#   0x08  JMP 0x04   → [0x06, 0x04]   ← else jump back to SUB
#   0x0A  HALT       → [0xFF]
#
# Execution trace (expected):
#   A=3 → SUB → A=2  → PRINT 2  → not zero → loop
#   A=2 → SUB → A=1  → PRINT 1  → not zero → loop
#   A=1 → SUB → A=0  → PRINT 0  → zero!    → JZ fires → HALT
# ---------------------------------------------------------------------------

source_program = [
    "# -----------------------------------------------",
    "# Countdown loop: counts A down from 3 to 0",
    "# Demonstrates: LOAD, SUB, PRINT, JMP, JZ, HALT",
    "# -----------------------------------------------",
    "LOAD A 3",    # A = 3  (start value)
    "LOAD B 1",    # B = 1  (decrement step)
    #              # --- loop top at byte address 0x04 ---
    "SUB",         # A = A - B  (sets zero_flag when A reaches 0)
    "PRINT",       # print current value of A
    "JZ  0x0A",    # if zero_flag set → jump to HALT at 0x0A
    "JMP 0x04",    # else → jump back to SUB at 0x04
    "HALT",        # address 0x0A
]


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    program = assemble(source_program)

    print("Assembled machine code:")
    for i, byte in enumerate(program):
        print(f"  [{i:#04x}] {byte:#04x}")
    print()

    cpu = CPU()
    cpu.load_program(program)
    print("Starting CPU execution")
    print("-" * 40)
    cpu.run()
    print("-" * 40)
    print("CPU stopped")
