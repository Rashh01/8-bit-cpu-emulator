from cpu import CPU

# assembler helper ----------------------------------------------------------

def assemble(lines):
    """Convert a list of assembly instructions into machine code bytes.
    Each instruction is a string like 'LOAD A 10' or 'ADD'.
    """
    op_map = {
        'LOAD': {'A': 0x01, 'B': 0x02},
        'ADD': 0x03,
        'SUB': 0x04,
        'PRINT': 0x05,
        'HALT': 0xFF,
    }

    program = []

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        instr = parts[0].upper()

        if instr == 'LOAD':
            if len(parts) != 3:
                raise ValueError(f"Bad LOAD syntax: {raw}")
            reg = parts[1].upper()
            imm = int(parts[2]) & 0xFF
            opcode = op_map['LOAD'].get(reg)
            if opcode is None:
                raise ValueError(f"Unknown register '{reg}' in {raw}")
            program.append(opcode)
            program.append(imm)
        else:
            opcode = op_map.get(instr)
            if opcode is None:
                raise ValueError(f"Unknown instruction '{instr}'")
            program.append(opcode)

    return program


# demonstration program in assembly-style text -----------------------------
source_program = [
    "# load 10 into A and 20 into B then add",
    "LOAD A 10",
    "LOAD B 20",
    "ADD",
    "PRINT",

    "# subtract 5 from A (via B) and show result",
    "LOAD B 5",
    "SUB",
    "PRINT",

    "HALT",
]

if __name__ == "__main__":
    program = assemble(source_program)
    cpu = CPU()
    cpu.load_program(program)
    print("Starting CPU execution")
    cpu.run()
    print("CPU stopped")
