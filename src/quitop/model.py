"""Modelo de leitura e histórico compartilhado pelas abas."""
from __future__ import annotations

import collections
from dataclasses import dataclass

SPARK = "▁▂▃▄▅▆▇█"


@dataclass
class Reading:
    key: str
    label: str
    value: float
    unit: str = "°C"
    warn: float = 65.0  # a partir daqui a cor fica amarela
    crit: float = 90.0  # a partir daqui a cor fica vermelha
    limit: str = "-"  # texto da coluna Limite
    scale: tuple[float, float] | None = None  # None: escala relativa à janela
    highlight: bool = False
    text: str | None = None  # substitui o valor numérico na coluna Valor


class History:
    def __init__(self, size: int = 30):
        self.size = size
        self._data: dict[str, collections.deque] = collections.defaultdict(
            lambda: collections.deque(maxlen=self.size)
        )

    def push(self, key: str, value: float) -> None:
        self._data[key].append(value)

    def spark(self, key: str, scale: tuple[float, float] | None = None) -> str:
        h = self._data.get(key)
        if not h or len(h) < 2:
            return ""
        lo, hi = scale if scale else (min(h), max(h))
        rng = (hi - lo) or 1
        out = []
        for x in h:
            i = int((x - lo) / rng * 7)
            out.append(SPARK[max(0, min(7, i))])
        return "".join(out)


def level_style(value: float, warn: float, crit: float) -> str:
    if value >= crit:
        return "bold red"
    if value >= warn:
        return "yellow"
    return "green"


def bar(value: float, full: float, width: int = 20) -> str:
    n = max(0, min(width, int(value / full * width))) if full else 0
    return "█" * n + "░" * (width - n)
