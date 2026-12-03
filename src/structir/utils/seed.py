from __future__ import annotations

import os
import random


def set_seed(seed: int) -> None:
    """Seed stdlib RNG. (numpy/torch are seeded only if/when they are imported by a stage.)"""
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
