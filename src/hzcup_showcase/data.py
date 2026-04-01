from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .config import BASE_TIMES


@dataclass(frozen=True)
class InputData:
    baseline_times: np.ndarray
    baseline_power: np.ndarray
    monthly_irradiance: np.ndarray
    month_labels: np.ndarray


def _to_month_int(value: object, default: int) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def load_input_data(excel_path: Path, baseline_times: np.ndarray | None = None) -> InputData:
    excel_path = Path(excel_path)
    if not excel_path.exists():
        raise FileNotFoundError(f"Excel file not found: {excel_path}")

    baseline_times = BASE_TIMES.copy() if baseline_times is None else np.asarray(baseline_times, dtype=float)

    sheet1 = pd.read_excel(excel_path, sheet_name="Sheet1")
    sheet2 = pd.read_excel(excel_path, sheet_name="Sheet2")

    baseline_power = sheet1.iloc[:, 1].to_numpy(dtype=float)
    if baseline_power.size != baseline_times.size:
        raise ValueError(
            "Baseline time count does not match power sample count: "
            f"{baseline_times.size} vs {baseline_power.size}"
        )

    monthly_irradiance = sheet2.iloc[:, 1].to_numpy(dtype=float)
    if monthly_irradiance.size != 12:
        raise ValueError(f"Expected 12 monthly irradiance values, got {monthly_irradiance.size}")

    month_col = sheet2.iloc[:, 0].to_numpy()
    month_labels = np.array([_to_month_int(v, i + 1) for i, v in enumerate(month_col)], dtype=int)

    return InputData(
        baseline_times=baseline_times,
        baseline_power=baseline_power,
        monthly_irradiance=monthly_irradiance,
        month_labels=month_labels,
    )
