'''
The BENCH emulator.

A high level, easy to modify and play with, moddable custom 8-bit emulator.
'''

# Import system stuff
import sys
import os

text_mode = True # Normally false but since textual mode not working fully yet

# Import graphics library
try:
    from textual.app import App, ComposeResult # Import App and ComposeResult from textual.app
    # Import widgets from textual.widgets
    from textual.widgets import Button, Static, TabbedContent, TabPane
    from textual.containers import Horizontal, VerticalGroup, Center
except Exception as e: # Check for an exception
    # If there IS an exception, handle it.
    print(f"Unable to initialize textual. {e}")
    # and tell the user it can't load textual
    print("Press enter to continue into text only mode.")
    input()
    text_mode = True

# Import the chip libraries
from chips.cpu import CPU # Import CPU class
from chips.memory import SRAM # Import SRAM class
from chips.systembus import SystemBus # Import System Bus class

# ========== Textual ==========

if not text_mode:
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

# ========== Text ============
def text():
    # Initialize the system bus
    bus = SystemBus()
    print("Bus initialized")

    # Initialize the virtual memory chip and make it a size of 65535
    memory = SRAM(0xFFFF)
    print("Memory initialized")

    # Grab a program by asking the user to provide a path
    # and then use that path to provide where the program is
    program:list[int] = []
    program_path = input(f"Input path to program. CWD is: \"{ os.getcwd()}\". >  ")
    with open(program_path, "rb") as file:
        program += file.read()
    file.close()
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
            case "help": # Check if help has been typed
                print("""
exit - exits the program
help - shows this message
load - loads a program from the file system
prog - starts a simple programming mode
    exit - loads the new program and exits programming mode
    help - shows all instructions and their bytecode
    list - lists the bytes in the new program
""")
            case "load": # Check if load has been typed
                # Grab a program by asking the user to provide a path
                # and then use that path to provide where the program is
                program_length = len(program)
                program.clear()
                program_path = input(f"Input path to program. CWD is: \"{ os.getcwd()}\". >  ")
                with open(program_path, "rb") as file:
                    program += file.read()
                file.close()
                program += [0] * (program_length - len(program))
                memory.write_program(program, (0x00, 0x20)) # Write the program and set the start address to 0x2000
                cpu.reset()
            case "prog": # Program mode
                print("Programming:\n")
                program_length = len(program)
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
                                program = new_program + [0] * (program_length - len(program))
                                memory.write_program(program, (0x00, 0x20))
                                cpu.reset()
                                break
                            case "help":
                                print('''
<decimal code>:<instruction>

0:nop, 1:jmp_a, 
17:lda_i, 18:lda_a, 19:sta_a,
33:ldx_i, 34:ldx_a, 35:stx_a, 36:inx, 37:dex, 
49:ldy_i, 50:ldy_a, 51:sty_a, 52:iny, 53:dey,
65:inc_a, 66:dec_a,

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
    if not text_mode:
        app = BENCH()
        app.run()
    else:
        text()
