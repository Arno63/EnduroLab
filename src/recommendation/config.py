"""Memuat konfigurasi engine dari folder config/ di root project.

Lokasi bisa diganti lewat environment variable ENDUROLAB_CONFIG_DIR.
"""

import json
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = Path(os.environ.get("ENDUROLAB_CONFIG_DIR", PROJECT_ROOT / "config"))


def _load_json(filename):
    with open(CONFIG_DIR / filename, "r", encoding="utf-8") as file:
        return json.load(file)


RECOMMENDATION_CONFIG = _load_json("recommendation_config_v1.json")
SAFETY_CONFIG = _load_json("safety_config_v1.json")
