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
    from textual.widgets import Button, Static, TabbedContent, TabPane
    from textual.containers import Horizontal, VerticalGroup, Center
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
    Toolbar {
        height: 1;
    }

    Toolbar Button {
        min-width: 0;
        background-tint: $background;
    }
"""
    def compose(self) -> ComposeResult:
        """Compose the tabs for the toolbar"""
        yield Button("Quit", id="quit", compact=True)
        yield Button("Load ROM", compact=True)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if button_id == "quit":
            sys.exit()


class Title(Center):
    """Title for UIs"""
    def compose(self) -> ComposeResult:
        yield Static("")

class ExecutionTab(VerticalGroup):
    """Execution controls tab"""
    DEFAULT_CSS = """
    .title {
        align: center top;
    }

    .button_step {
        height: 1;
        margin: 1;
    }
"""
    def compose(self) -> ComposeResult:
        yield Static("Execution", classes="title")
        yield Button("Step", compact=True, classes="button_step")

class ToolsWindowWidget(Static):
    """Tab Bar for the Tools section of the TUI"""
    DEFAULT_CSS = """
    ToolsWindowWidget {
        width: 20%;
        height: 100%;
        border: solid gray;
    }
""" 
    def compose(self) -> ComposeResult:
        with TabbedContent():
            with TabPane("Execution"):
                yield ExecutionTab()

class MainWindowWidget(Static):
    """Tab Bar for the Tools section of the TUI"""
    DEFAULT_CSS = """
    MainWindowWidget {
        width: 80%;
        height: 100%;
        border: solid gray;
    }
""" 
    def compose(self) -> ComposeResult:
        with TabbedContent():
            with TabPane("Test"):
                yield Static("test")

class StatusBar(Horizontal):
    """Status bar at the bottom of the window"""
    DEFAULT_CSS = """
    StatusBar {
        height: 1;
        width: 100%;
    }
"""
    def compose(self) -> ComposeResult:
        yield Static("Status Bar")


class BENCH(App): # Textual app class
    """Textual graphics mode for BENCH"""
    def compose(self) -> ComposeResult:
        """Compose the widgets for the TUI"""
        yield Toolbar()
        with Horizontal():
            yield ToolsWindowWidget()
            yield MainWindowWidget()
        yield StatusBar()

# ========== Textual ==========

# ========== Curses ===========
# ========== Curses ===========

# ========== Text ============
def text():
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

# ========== Text ============

if __name__ == "__main__":
    app = BENCH()
    app.run()