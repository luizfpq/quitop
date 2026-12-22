"""Aplicação Textual com duas abas: Temperaturas e CPU / GPU."""
from __future__ import annotations

from rich.panel import Panel
from rich.text import Text
from textual import work
from textual.app import App, ComposeResult
from textual.containers import VerticalScroll
from textual.widgets import Footer, Header, Static, TabbedContent, TabPane

from . import __version__
from .model import History
from .render import render_groups
from .sensors import collect_temps
from .usage import cpu_usage, gpu_usage, memory_usage

FAN_VOLT_NOTE = (
    "Ventoinhas (RPM) e tensoes dependem do chip Super I/O da placa. Se o kernel nao o "
    "reconhece (it87, nct6775), o Linux nao expoe essas leituras."
)


class QuitopApp(App):
    TITLE = f"quitop v{__version__}"
    SUB_TITLE = ""
    BINDINGS = [
        ("q", "quit", "Sair"),
        ("1", "tab('temps')", "Temperaturas"),
        ("2", "tab('usage')", "CPU / GPU"),
        ("p", "pause", "Pausar"),
    ]
    CSS = """
    TabPane { padding: 0; }
    VerticalScroll { height: 1fr; }
    """

    def __init__(self, interval: float = 2.0) -> None:
        super().__init__()
        self.interval = interval
        self.paused = False
        self.hist = History()

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with TabbedContent(initial="temps"):
            with TabPane("Temperaturas", id="temps"):
                yield VerticalScroll(Static(id="temps-body"))
            with TabPane("CPU / GPU", id="usage"):
                yield VerticalScroll(Static(id="usage-body"))
        yield Footer()

    def on_mount(self) -> None:
        import psutil

        psutil.cpu_percent(percpu=True)  # primeira chamada devolve 0, descarta
        self.refresh_data()
        self.set_interval(self.interval, self.refresh_data)

    def action_tab(self, name: str) -> None:
        self.query_one(TabbedContent).active = name

    def action_pause(self) -> None:
        self.paused = not self.paused
        self.sub_title = "pausado" if self.paused else ""

    @work(thread=True, exclusive=True)
    def refresh_data(self) -> None:
        if self.paused:
            return
        temps = collect_temps()
        usage = {"CPU": cpu_usage(), "Memoria": memory_usage(), "GPU": gpu_usage()}
        self.call_from_thread(self._update, temps, usage)

    def _update(self, temps, usage) -> None:
        body = render_groups(temps, self.hist, unit_max=True)
        note = Panel(Text(FAN_VOLT_NOTE, style="yellow"), title="[bold]Ventoinhas e tensoes[/]",
                     border_style="yellow")
        self.query_one("#temps-body", Static).update(_join(body, note))
        self.query_one("#usage-body", Static).update(render_groups(usage, self.hist))


def _join(group, extra):
    from rich.console import Group

    return Group(group, extra)


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser(prog="quitop", description=__doc__)
    ap.add_argument("-i", "--interval", type=float, default=2.0, help="segundos entre leituras")
    ap.add_argument("--version", action="version", version=__version__)
    args = ap.parse_args()
    QuitopApp(interval=max(0.5, args.interval)).run()


if __name__ == "__main__":
    main()
