class CPU:
    """
    8-bit CPU Emulator.

    Registers
    ---------
    A, B        : 8-bit general-purpose registers (values 0–255)
    PC          : Program Counter — index of the next byte to fetch from memory
    zero_flag   : Set when the result of ADD or SUB equals exactly 0
    carry_flag  : Set when ADD overflows past 255, or SUB borrows (goes negative)

    Memory
    ------
    A flat list of `memory_size` bytes (default 256).
    Programs are loaded starting at address 0x00.

    Fetch-Decode-Execute cycle
    --------------------------
    run() repeatedly calls execute() until a HALT instruction sets
    self.running = False.
    """

    # Human-readable names for every supported opcode
    OPCODES = {
        0x01: "LOAD A",   # load immediate value into A
        0x02: "LOAD B",   # load immediate value into B
        0x03: "ADD",      # A = A + B  (sets zero_flag / carry_flag)
        0x04: "SUB",      # A = A - B  (sets zero_flag / carry_flag)
        0x05: "PRINT",    # print decimal value of A
        0x06: "JMP",      # unconditional jump to address
        0x07: "JZ",       # jump to address only if zero_flag is True
        0xFF: "HALT",     # stop execution
    }

    def __init__(self, memory_size: int = 256) -> None:
        # --- 8-bit general-purpose registers ---
        self.A: int = 0
        self.B: int = 0

        # --- program counter ---
        self.pc: int = 0

        # --- flags register ---
        # zero_flag  : last arithmetic result was zero
        # carry_flag : ADD overflowed (>255) or SUB underflowed (<0)
        self.zero_flag:  bool = False
        self.carry_flag: bool = False

        # --- memory (256 bytes = full 8-bit address space) ---
        self.memory: list[int] = [0] * memory_size

        # --- execution state ---
        self.running: bool = False

    # ------------------------------------------------------------------
    # Program loading
    # ------------------------------------------------------------------

    def load_program(self, program: list[int]) -> None:
        """Copy assembled machine-code bytes into memory starting at 0x00."""
        for i, val in enumerate(program):
            self.memory[i] = val
        self.pc = 0
        self.running = True

    # ------------------------------------------------------------------
    # Internal helper
    # ------------------------------------------------------------------

    def _fetch(self) -> int:
        """Read one byte from memory at PC and advance PC."""
        byte = self.memory[self.pc]
        self.pc += 1
        return byte

    def _update_flags(self, raw_result: int) -> int:
        """
        Apply 8-bit masking, then update zero_flag and carry_flag.

        Parameters
        ----------
        raw_result : the unmasked arithmetic result (may be > 255 or negative)

        Returns
        -------
        The masked 8-bit result stored back into register A.
        """
        self.carry_flag = raw_result > 0xFF or raw_result < 0
        result8 = raw_result & 0xFF
        self.zero_flag = (result8 == 0)
        return result8

    # ------------------------------------------------------------------
    # Execute one instruction
    # ------------------------------------------------------------------

    def execute(self) -> None:
        """Fetch and execute a single instruction."""
        addr = self.pc          # address of this instruction (for trace)
        opcode = self._fetch()

        name = self.OPCODES.get(opcode, f"???({opcode:#04x})")
        print(f"PC={addr:#04x}: {name}")

        # ---- LOAD A ------------------------------------------------
        if opcode == 0x01:
            imm = self._fetch() & 0xFF   # clamp immediate to 8 bits
            old = self.A
            self.A = imm
            print(f"    -> A changed {old:#04x} -> {self.A:#04x}")

        # ---- LOAD B ------------------------------------------------
        elif opcode == 0x02:
            imm = self._fetch() & 0xFF   # clamp immediate to 8 bits
            old = self.B
            self.B = imm
            print(f"    -> B changed {old:#04x} -> {self.B:#04x}")

        # ---- ADD ---------------------------------------------------
        elif opcode == 0x03:
            old = self.A
            raw = self.A + self.B
            self.A = self._update_flags(raw)
            print(f"    -> A = (A + B) = {old:#04x} + {self.B:#04x} = {self.A:#04x}")
            print(f"    -> zero_flag={self.zero_flag}  carry_flag={self.carry_flag}")

        # ---- SUB ---------------------------------------------------
        elif opcode == 0x04:
            old = self.A
            raw = self.A - self.B
            self.A = self._update_flags(raw)
            print(f"    -> A = (A - B) = {old:#04x} - {self.B:#04x} = {self.A:#04x}")
            print(f"    -> zero_flag={self.zero_flag}  carry_flag={self.carry_flag}")

        # ---- PRINT -------------------------------------------------
        elif opcode == 0x05:
            print(f"    [OUTPUT] A = {self.A}")

        # ---- JMP (unconditional jump) ------------------------------
        elif opcode == 0x06:
            target = self._fetch()       # 1-byte absolute address
            self.pc = target
            print(f"    -> JMP to {target:#04x}  (PC now {self.pc:#04x})")

        # ---- JZ (jump if zero_flag is set) -------------------------
        elif opcode == 0x07:
            target = self._fetch()       # 1-byte absolute address
            if self.zero_flag:
                self.pc = target
                print(f"    -> zero_flag SET — jumping to {target:#04x}")
            else:
                print(f"    -> zero_flag clear — no jump (PC={self.pc:#04x})")

        # ---- HALT --------------------------------------------------
        elif opcode == 0xFF:
            print("    HALT encountered, stopping execution")
            self.running = False

        # ---- Unknown opcode ----------------------------------------
        else:
            raise ValueError(
                f"Unknown opcode: {opcode:#04x} at {addr:#04x}"
            )

    # ------------------------------------------------------------------
    # Main run loop
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Run the fetch-decode-execute cycle until HALT."""
        while self.running:
            self.execute()
