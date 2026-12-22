"""Coleta de temperaturas via lm-sensors (sensors -j) e nvidia-smi."""
from __future__ import annotations

import collections
import json
import subprocess

from .config import load_labels
from .model import Reading

GROUPS = ("CPU", "GPU", "Armazenamento", "Placa-mae", "Rede")


def run(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def classify(chip: str) -> str:
    if chip.startswith(("coretemp", "k10temp", "zenpower", "cpu_thermal")):
        return "CPU"
    if chip.startswith(("nvme", "drivetemp")):
        return "Armazenamento"
    if chip.startswith(("iwlwifi", "mt76", "ath", "rtw", "r8", "iwl")):
        return "Rede"
    if chip.startswith(("amdgpu", "nouveau", "radeon")):
        return "GPU"
    return "Placa-mae"


def disk_name(chip: str) -> str:
    """drivetemp-scsi-4-0 -> 'sdc MODELO', cruzando o host SCSI com o lsblk."""
    try:
        host = chip.split("scsi-")[1].split("-")[0]
    except IndexError:
        return chip
    for line in run(["lsblk", "-dno", "NAME,MODEL,HCTL"]).splitlines():
        p = line.split()
        if len(p) >= 2 and p[-1].startswith(host + ":"):
            return f"{p[0]} {' '.join(p[1:-1])}".strip()
    return chip


def _first(vals: dict, suffixes: tuple[str, ...], prefix: str = "temp") -> float | None:
    for k, v in vals.items():
        if k.startswith(prefix) and k.endswith(suffixes) and isinstance(v, (int, float)):
            return float(v)
    return None


def parse_sensors(data: dict, labels: dict | None = None) -> dict[str, list[Reading]]:
    labels = labels or {}
    groups: dict[str, list[Reading]] = collections.OrderedDict((g, []) for g in GROUPS)
    for chip, feats in data.items():
        for label, vals in feats.items():
            if not isinstance(vals, dict):
                continue
            t = _first(vals, ("_input",))
            if t is None:
                continue
            hi = _first(vals, ("_max", "_high"))
            cr = _first(vals, ("_crit",))
            if hi is not None and hi > 200:
                hi = None
            if cr is not None and cr > 200:
                cr = None
            group = classify(chip)
            chip_name = chip.rsplit("-", 2)[0] if chip.count("-") >= 2 else chip.split("-")[0]
            shown = label
            if group == "Armazenamento":
                shown = disk_name(chip) if chip.startswith("drivetemp") else f"{chip_name} {label}"
            elif group == "Placa-mae":
                shown = f"{chip_name} {label}"
            highlight = False
            if shown in labels:
                shown, highlight = labels[shown]
            groups[group].append(_reading(f"{chip}:{label}", shown, t, hi, cr, highlight))
    return groups


def _reading(key, label, t, hi, cr, highlight=False) -> Reading:
    crit = cr if cr else (hi + 10 if hi else 100.0)
    warn = (hi - 15) if hi else 65.0
    if hi and cr:
        limit = f"{hi:.0f}/{cr:.0f}"
    elif cr:
        limit = f"{cr:.0f}"
    elif hi:
        limit = f"{hi:.0f}"
    else:
        limit = "-"
    return Reading(key, label, t, "°C", warn=warn, crit=crit - 5, limit=limit,
                   scale=None, highlight=highlight)


def gpu_temps() -> list[Reading]:
    out = run(["nvidia-smi", "--query-gpu=name,temperature.gpu,temperature.memory",
               "--format=csv,noheader,nounits"]).strip()
    rs: list[Reading] = []
    for i, line in enumerate(out.splitlines()):
        p = [x.strip() for x in line.split(",")]
        if len(p) < 2 or not p[1].replace(".", "").isdigit():
            continue
        rs.append(_reading(f"gpu{i}", p[0], float(p[1]), 83.0, 93.0))
        if len(p) > 2 and p[2].replace(".", "").isdigit():
            rs.append(_reading(f"gpu{i}m", p[0] + " mem", float(p[2]), 95.0, 105.0))
    return rs


def collect_temps() -> dict[str, list[Reading]]:
    raw = run(["sensors", "-j"])
    try:
        data = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        data = {}
    groups = parse_sensors(data, load_labels())
    groups["GPU"].extend(gpu_temps())
    return {k: v for k, v in groups.items() if v}
