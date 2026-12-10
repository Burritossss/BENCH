'''
The BENCH emulator.

A high level, easy to modify and play with, moddable custom 8-bit emulator.
'''

# Import system stuff
import sys

# Import graphics library
try:
    from textual.app import App, ComposeResult # Import App and ComposeResult from textual.app
    # Import widgets from textual.widgets
    from textual.widgets import Header, Footer, Button, Tab, Tabs
    from textual.containers import Horizontal 
except Exception as e: # Check for an exception
    # If there IS an exception, handle it.
    print(f"Unable to initialize textual. {e}")
    print("Press enter to continue")
    input()
    sys.exit(1)
    # and tell the user it can't load textual

# Import the chip libraries
from chips.cpu import CPU # Import CPU class
from chips.memory import SRAM # Import SRAM class
from chips.systembus import SystemBus # Import System Bus class

# ========== Textual ==========

class Toolbar(Horizontal):
    """Toolbar at the top of the application"""
    DEFAULT_CSS = """
    .toolbar {
            height: 1;
    }

    .toolbar Button {
            margin-right: 1;
    }
"""
    def compose(self) -> ComposeResult:
        """Compose the tabs for the toolbar"""
        with Horizontal(classes="toolbar"):
            yield Button("Quit", compact=True)
            yield Button("Load ROM", compact=True)

class BENCH(App): # Textual app class
    """Textual graphics mode for BENCH"""
    def compose(self) -> ComposeResult:
        """Compose the widgets for the TUI"""
        yield Header()
        yield Toolbar()
        yield Footer()

# ========== Textual ==========

def debug():
    # Initialize the system bus
    bus = SystemBus()

    # Initialize the virtual memory chip and make it a size of 65535
    memory = SRAM(0xFFFF)

    # Define a program and write the program to ROM space in memory
    program:list[int] = [
        0x24, 0x01, 0x00, 0x20
    ]
    memory.write_program(program, (0x00, 0x20)) # Write the program and set the start address to 0x2000

    bus.map_device(0, 0xFFFF, memory) # Map memory to the bus
    cpu = CPU(bus) # Create the CPU object
    # Loop
    while True:
        cpu.fetch_decode_execute() # Tick the cpu once
        print(f"A: 0x{cpu.a.value:02x}; X: 0x{cpu.x.value:02x}; Y: 0x{cpu.y.value:02x}; PC: 0x{cpu.pc.value:04x}")
        
        inp = input().lower()
        match inp: # Check what the user has input
            case "exit": # Check if exit has been typed
                break
            case "prog": # Program mode
                print("Programming:\n")
                program.clear()
                new_program:list[int] = []
                while True:
                    text_code = input()
                    try:
                        code = int(text_code)
                        new_program.append(code)
                    except:
                        match text_code.lower():
                            case "exit":
                                program = new_program
                                memory.write_program(program, (0x00, 0x20))
                                cpu.reset()
                                break
                            case "help":
                                print('''
0x00:nop, 0x01:jmp_a, 
0x11:lda_i, 0x12:lda_a, 0x13:sta_a,
0x21:ldx_i, 0x22:ldx_a, 0x23:stx_a, 0x24:inx, 0x25:dex, 
0x31:ldy_i, 0x32:ldy_a, 0x33:sty_a, 0x34:iny, 0x35:dey,
0x41:inc_a, 0x42:dec_a,

''')
                            case "list":
                                for progcode in new_program:
                                    print(progcode)
                                print()
                            case "":
                                pass
                            case _:
                                print("Invalid code")
            case _:
                pass

if __name__ == "__main__":
    app = BENCH()
    app.run()