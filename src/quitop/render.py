"""Renderização das tabelas (layout único para as duas abas)."""
from __future__ import annotations

from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .model import History, Reading, bar, level_style


def render_group(name: str, readings: list[Reading], hist: History, subtitle: str = "") -> Panel:
    tb = Table(expand=True, box=None, padding=(0, 1))
    tb.add_column("Sensor", ratio=3)
    tb.add_column("Valor", justify="right", width=12)
    tb.add_column("Nivel", width=22)
    tb.add_column("Tendencia", width=30)
    tb.add_column("Limite", justify="right", width=12)
    worst = "green"
    for r in readings:
        hist.push(r.key, r.value)
        style = level_style(r.value, r.warn, r.crit)
        if style != "green":
            worst = style.replace("bold ", "") if worst != "red" else worst
        full = r.scale[1] if r.scale else r.crit + 5
        value = r.text or f"{r.value:.1f}{r.unit}"
        label = Text(f"★ {r.label}", style="bold magenta") if r.highlight else Text(r.label)
        tb.add_row(label, Text(value, style=style), Text(bar(r.value, full), style=style),
                   Text(hist.spark(r.key, r.scale), style="cyan"), r.limit)
    return Panel(tb, title=f"[bold]{name}[/]", subtitle=subtitle, border_style=worst)


def render_groups(groups: dict[str, list[Reading]], hist: History,
                  subtitles: dict[str, str] | None = None, unit_max: bool = False) -> Group:
    subtitles = subtitles or {}
    panels = []
    for name, rs in groups.items():
        if not rs:
            continue
        sub = subtitles.get(name, "")
        if unit_max:
            m = max(r.value for r in rs if r.unit == "°C")
            sub = f"max {m:.0f}°C" + (f"  |  {sub}" if sub else "")
        panels.append(render_group(name, rs, hist, sub))
    if not panels:
        panels.append(Panel(Text("Nenhum dado disponivel.", style="yellow")))
    return Group(*panels)
