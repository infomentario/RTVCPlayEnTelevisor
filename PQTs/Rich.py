# -*- coding: utf-8 -*-

from argparse import HelpFormatter

from rich.console import Console
from rich.table import Table
from rich.text import Text

from rich.progress import Progress, BarColumn, TextColumn


class CustomRichHelpFormatter(HelpFormatter):
    def __init__(self, prog):
        super().__init__(prog, max_help_position=30, width=100)
        self.console = Console()

    def format_help(self):
        self._print_menu()

    def _Table(self, rows, title):
        self.console.print(Text(f"\n  {title}"))
        table = Table(box=None, show_header=False)
        table.add_column("", justify="left", style="cyan", min_width=9, no_wrap=True)
        table.add_column("", justify="left", style="cyan", width=23, no_wrap=True)
        table.add_column("", justify="left", style="green", no_wrap=True)
        for row in rows:
            table.add_row(*row)
        self.console.print(table)

    def _print_menu(self):
        opciones = [
            ("", "--scrapy", "Inciar Scrapy de Urls"),
            ("", "--multimedia", "Generar ficheros multimedia"),
            ("", "--m3u", "Generar ficheros m3u"),
        ]

        self._Table(opciones, " Opciones:")

    def print_help(self):
        self._print_menu()


class InfoRich():
    def __init__(self):
        self.progress = Progress(
            TextColumn("[bold cyan]Urls"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}")
        )

    def start(self, total):
        self.progress.start()
        self.task = self.progress.add_task("Urls", total=total)

    def advance(self):
        self.progress.update(self.task, advance=1)

    def stop(self):
        self.progress.stop()
