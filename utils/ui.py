from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.spinner import Spinner
import time

console = Console()

JARVIS_BANNER = """
   __ ___  _____   _____ ___ 
  / /  / \ |  _ \ \ / /_ _/ ___|
 / /  / _ \| |_) \ V / | |\___ \\
/ /__| ___ \  _ < | |  | | ___) |
\____/_/   \_\_| \_\|_| |___|____/
      PERSONAL ASSISTANT
"""

def print_banner():
    banner_text = Text(JARVIS_BANNER, style="bold cyan")
    console.print(Panel(banner_text, border_style="blue"))

def print_jarvis(text):
    console.print(f"[bold cyan]JARVIS:[/bold cyan] {text}")

def print_user_input_prompt():
    return "[bold green]USER:[/bold green] "

def show_spinner(text="Processing..."):
    return Live(Spinner("dots", text=text, style="cyan"), refresh_per_second=10, transient=True)

def print_error(text):
    console.print(Panel(f"[bold red]ERROR:[/bold red] {text}", border_style="red"))

def print_success(text):
    console.print(f"[bold green]✔[/bold green] {text}")
