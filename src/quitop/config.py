"""Rótulos opcionais por placa.

Arquivo: ~/.config/quitop/labels.toml (ou o caminho em QUITOP_LABELS).

    [labels]
    "gigabyte_wmi temp5" = { name = "VRM", highlight = true }
    "gigabyte_wmi temp3" = "Socket CPU"

A chave é "<chip> <label>", como aparece na tabela, sem o sufixo de barramento.
"""
from __future__ import annotations

import os
import tomllib
from pathlib import Path


def labels_path() -> Path:
    env = os.environ.get("QUITOP_LABELS")
    if env:
        return Path(env)
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "quitop" / "labels.toml"


def load_labels(path: Path | None = None) -> dict[str, tuple[str, bool]]:
    p = path or labels_path()
    try:
        raw = tomllib.loads(p.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    out: dict[str, tuple[str, bool]] = {}
    for key, val in raw.get("labels", {}).items():
        if isinstance(val, str):
            out[key] = (val, False)
        elif isinstance(val, dict) and "name" in val:
            out[key] = (str(val["name"]), bool(val.get("highlight", False)))
    return out
