import json
import platform
import shutil
import subprocess
from collections.abc import Iterable, Iterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from evtx import PyEvtxParser

# ===========================================================================
# 3. Lecture des .txt (générateurs)
# ===========================================================================
def read_txt(path: Path) -> Iterator[str]:
    """Générateur : lit un fichier .txt ligne par ligne, à la demande."""
    with path.open(encoding="utf-8", errors="replace") as file:
        for line in file:
            yield line.rstrip("\n")


def read_many(paths: Iterable[Path]) -> Iterator[str]:
    """Sous-générateur : enchaîne plusieurs fichiers avec yield from."""
    for path in paths:
        try:
            yield from read_txt(path)
        except FileNotFoundError:
            print(f"[!] Fichier introuvable : {path} - ignoré")