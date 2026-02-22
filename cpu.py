class CPU:
    # opcode definitions for easy reference
    OPCODES = {
        0x01: "LOAD A",
        0x02: "LOAD B",
        0x03: "ADD",
        0x04: "SUB",
        0x05: "PRINT",
        0xFF: "HALT",
    }

    def __init__(self, memory_size=256):
        # 8-bit registers
        self.A = 0
        self.B = 0
        self.memory = [0] * memory_size
        self.pc = 0  # program counter
        self.running = True

    def load_program(self, program):
        """Load a list of integer opcodes and operands into memory."""
        for i, val in enumerate(program):
            self.memory[i] = val

    def fetch(self):
        byte = self.memory[self.pc]
        self.pc = (self.pc + 1) % len(self.memory)
        return byte

    def execute(self):
        opcode = self.fetch()
        name = self.OPCODES.get(opcode, f"UNKNOWN({opcode:#02x})")
        print(f"PC=0x{self.pc-1:02X}: {name}")

        if opcode == 0x01:  # LOAD A, immediate
            value = self.fetch()
            old = self.A
            self.A = value & 0xFF
            print(f"    -> A changed {old:#04x} -> {self.A:#04x}")
        elif opcode == 0x02:  # LOAD B, immediate
            value = self.fetch()
            old = self.B
            self.B = value & 0xFF
            print(f"    -> B changed {old:#04x} -> {self.B:#04x}")
        elif opcode == 0x03:  # ADD A, B -> A
            old = self.A
            self.A = (self.A + self.B) & 0xFF
            print(f"    -> A = (A + B) = {old:#04x} + {self.B:#04x} = {self.A:#04x}")
        elif opcode == 0x04:  # SUB A, B -> A
            old = self.A
            self.A = (self.A - self.B) & 0xFF
            print(f"    -> A = (A - B) = {old:#04x} - {self.B:#04x} = {self.A:#04x}")
        elif opcode == 0x05:  # PRINT A
            print(f"    [OUTPUT] A = {self.A}")
        elif opcode == 0xFF:  # HALT
            print("    HALT encountered, stopping execution")
            self.running = False
        else:
            raise ValueError(f"Unknown opcode: {opcode:#02x} at {self.pc-1}")

    def run(self):
        while self.running:
            self.execute()
