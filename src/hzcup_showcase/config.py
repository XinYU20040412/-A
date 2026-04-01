from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

LATITUDE_DEG = 30 + 35 / 60
DAY_OF_YEAR = np.array([15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349], dtype=int)
BASE_TIMES = np.arange(6.0, 19.0 + 0.5, 0.5)
FIT_INITIAL_GUESS = np.array([760.0, 8.0, 16.0, 10.0, 20.0], dtype=float)
AHP_MATRIX = np.array([[1.0, 1.0, 1.0 / 3.0], [1.0, 1.0, 1.0 / 3.0], [3.0, 3.0, 1.0]], dtype=float)
MORNING_THRESHOLD = 150.0
AFTERNOON_THRESHOLD = 100.0
WINTER_MONTH_INDEX = np.array([11, 0, 1], dtype=int)


@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    data_excel: Path
    figures_dir: Path
    tables_dir: Path
    cover_dir: Path

    @classmethod
    def from_root(cls, root: Path) -> "ProjectPaths":
        root = root.resolve()
        return cls(
            root=root,
            data_excel=root / "data" / "raw" / "附件.xlsx",
            figures_dir=root / "results" / "figures",
            tables_dir=root / "results" / "tables",
            cover_dir=root / "assets" / "cover",
        )

    def ensure(self) -> None:
        self.figures_dir.mkdir(parents=True, exist_ok=True)
        self.tables_dir.mkdir(parents=True, exist_ok=True)
        self.cover_dir.mkdir(parents=True, exist_ok=True)
