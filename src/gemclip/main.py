from __future__ import annotations

import sys
import time
import signal
import argparse
from typing import List, Set
from dataclasses import dataclass, field

import keyboard
import pyperclip
from rich import box
from rich.panel import Panel
from rich.console import Console

from .gemini_client import GeminiClient
from .code_extractor import extract_code_blocks, collapse_blocks

console = Console()


@dataclass
class ClipState:
    collected: List[str] = field(default_factory=list)
    seen_hashes: Set[int] = field(default_factory=set)

    last_text: str = ""

    def add(self, text: str) -> bool:
        h = hash(text)
        if h in self.seen_hashes:
            return False
        self.seen_hashes.add(h)
        self.collected.append(text)
        self.last_text = text
        return True

    def clear(self):
        self.collected.clear()
        self.seen_hashes.clear()
        self.last_text = ""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="gemclip", description="Clipboard -> AI Text/Code Generator"
    )
    p.add_argument(
        "--hotkey",
        default="ctrl+alt+g",
        help="Hotkey To Trigger AI Generation (e.g., 'ctrl+alt+g')",
    )
    p.add_argument(
        "--interval", type=float, default=0.5, help="Clipboard Poll Interval (seconds)"
    )
    p.add_argument(
        "--language",
        help="Optional Langauge Hint For Code Generation",
    )
    p.add_argument("--model", help="Override AI Model Name")
    p.add_argument(
        "--text-mode",
        action="store_true",
        help="Generate general Text Instead Of Code",
    )
    return p


def install_signal_handlers():
    def handler(sig, frame):
        console.print("\n[bold yellow]Exiting ...[/bold yellow]")
        sys.exit(0)

    signal.signal(signal.SIGINT, handler)
    signal.signal(signal.SIGTERM, handler)


def watch_clipboard(state: ClipState):
    try:
        text = pyperclip.paste()

    except pyperclip.PyperclipException as e:
        console.print(f"[red]Clipboard Error : {e}[/red]")
        return

    if text and text != state.last_text:
        if state.add(text):
            console.print(
                Panel.fit(
                    f"Captured Snippet : {text[:50]}{'...' if len(text) > 50 else ''}",
                    title=f"#{len(state.collected)}",
                    style="green",
                )
            )


def clear_clipboard(state: ClipState):
    state.clear()
    console.print("[dim]Clipboard State Cleared[/dim]")


def trigger_generation(state: ClipState, args):
    if not state.collected:
        console.print("[red]No Snippets Collected Yet![/red]")
        return

    console.print(Panel("Generating AI Response ...", style="cyan"))

    try:
        client = GeminiClient(model=args.model)
        if args.text_mode:
            response = client.generate_text(state.last_text)

        else:
            response = client.generate_code(
                state.last_text, language_hint=args.language
            )

        if not args.text_mode:
            blocks = extract_code_blocks(response)
            response = collapse_blocks(blocks)

        console.rule("AI Output")
        console.print(response, highlight=not args.text_mode)
        console.rule()

        pyperclip.copy(response)
        console.print("[dim]AI Output Copied To Clipboard[/dim]")

    except Exception as e:
        console.print(f"[red]Error during AI generation: {e}[/red]")
        return

    state.clear()
    console.print("[dim]State Cleared ...[/dim]")


def run():
    parser = build_parser()
    args = parser.parse_args()
    state = ClipState()

    install_signal_handlers()

    try:
        keyboard.parse_hotkey(args.hotkey)
    except ValueError as e:
        console.print(f"[red]Invalid HotKey Format : {e}[/red]")
        sys.exit(1)

    console.print(
        Panel(
            f"[bold]{args.hotkey}[/bold] → Generate {'Code' if not args.text_mode else 'Text'} From Latest Snippet\n"
            "Press Ctrl+C To Exit",
            title="gemclip",
            box=box.ROUNDED,
        )
    )

    def clipboard_watcher():
        while True:
            watch_clipboard(state)
            time.sleep(args.interval)

    import threading

    threading.Thread(target=clipboard_watcher, daemon=True).start()
    keyboard.add_hotkey(args.hotkey, lambda: trigger_generation(state, args))
    keyboard.add_hotkey("ctrl+alt+c", lambda: clear_clipboard(state))

    console.print("[dim]Copy Something, Press Hotkey To Generate ...[/dim]")
    keyboard.wait()


if __name__ == "__main__":
    run()
