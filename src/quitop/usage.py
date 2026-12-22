"""Coleta de uso de CPU (psutil) e GPU (nvidia-smi)."""
from __future__ import annotations

import os

import psutil

from .model import Reading
from .sensors import run

PCT = (0.0, 100.0)


def _pct(key, label, v, text=None) -> Reading:
    return Reading(key, label, v, "%", warn=60, crit=85, limit="100", scale=PCT, text=text)


def cpu_usage() -> list[Reading]:
    per = psutil.cpu_percent(percpu=True)
    total = sum(per) / len(per) if per else 0.0
    rs = [_pct("cpu", "CPU total", total)]
    rs += [_pct(f"cpu{i}", f"Thread {i}", v) for i, v in enumerate(per)]
    freq = psutil.cpu_freq()
    if freq and freq.max:
        rs.append(Reading("cpufreq", "Frequencia", freq.current, "MHz", warn=freq.max * 0.8,
                          crit=freq.max * 2, limit=f"{freq.max:.0f}", scale=(freq.min or 0, freq.max)))
    try:
        load = os.getloadavg()[0]
        n = psutil.cpu_count() or 1
        rs.append(Reading("load", "Load 1min", load, "", warn=n * 0.7, crit=n,
                          limit=f"{n}", scale=(0, n), text=f"{load:.2f}"))
    except OSError:
        pass
    return rs


def memory_usage() -> list[Reading]:
    vm = psutil.virtual_memory()
    sw = psutil.swap_memory()
    gb = 1024 ** 3
    rs = [_pct("ram", "RAM", vm.percent, f"{vm.used / gb:.1f}/{vm.total / gb:.1f} GB")]
    if sw.total:
        rs.append(_pct("swap", "Swap", sw.percent, f"{sw.used / gb:.1f}/{sw.total / gb:.1f} GB"))
    return rs


GPU_FIELDS = ("name,utilization.gpu,utilization.memory,memory.used,memory.total,"
              "power.draw,power.limit,clocks.gr,clocks.max.gr,temperature.gpu,fan.speed")


def _num(s: str) -> float | None:
    try:
        return float(s)
    except ValueError:
        return None


def gpu_usage() -> list[Reading]:
    out = run(["nvidia-smi", f"--query-gpu={GPU_FIELDS}", "--format=csv,noheader,nounits"]).strip()
    rs: list[Reading] = []
    multi = len(out.splitlines()) > 1
    for i, line in enumerate(out.splitlines()):
        p = [x.strip() for x in line.split(",")]
        if len(p) < 11:
            continue
        v = [_num(x) for x in p[1:]]
        util, _mutil, mused, mtot, pw, plim, clk, clkmax, _temp, fan = v
        pre = f"GPU{i} " if multi else "GPU "
        k = f"gpu{i}"
        if util is not None:
            rs.append(_pct(f"{k}u", pre + "uso", util, None))
        if mused is not None and mtot:
            rs.append(_pct(f"{k}m", pre + "VRAM", mused / mtot * 100,
                           f"{mused / 1024:.1f}/{mtot / 1024:.1f} GB"))
        if pw is not None and plim:
            rs.append(Reading(f"{k}p", pre + "potencia", pw, "W", warn=plim * 0.6, crit=plim * 0.9,
                              limit=f"{plim:.0f}", scale=(0, plim), text=f"{pw:.0f} W"))
        if clk is not None and clkmax:
            rs.append(Reading(f"{k}c", pre + "clock", clk, "MHz", warn=clkmax * 0.7,
                              crit=clkmax * 2, limit=f"{clkmax:.0f}", scale=(0, clkmax),
                              text=f"{clk:.0f} MHz"))
        if fan is not None:
            rs.append(_pct(f"{k}f", pre + "ventoinha", fan, None))
    return rs
