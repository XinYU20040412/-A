from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import curve_fit

from .config import DAY_OF_YEAR, FIT_INITIAL_GUESS, LATITUDE_DEG
from .data import InputData
from .solar_geometry import sunrise_sunset_solar_time


@dataclass(frozen=True)
class MonthModel:
    month: int
    day_of_year: int
    sunrise: float
    sunset: float
    fit_params: np.ndarray
    fit_times: np.ndarray
    fit_power: np.ndarray


def bihill_curve(x: np.ndarray, pm: float, ka: float, ki: float, ha: float, hi: float) -> np.ndarray:
    x_arr = np.asarray(x, dtype=float)
    x_safe = np.clip(x_arr, 1e-6, None)
    return pm / ((1.0 + (ka / x_safe) ** ha) * (1.0 + (x_safe / ki) ** hi))


def fit_bihill_curve(
    times: np.ndarray,
    power: np.ndarray,
    initial_guess: np.ndarray | None = None,
) -> np.ndarray:
    guess = FIT_INITIAL_GUESS if initial_guess is None else np.asarray(initial_guess, dtype=float)
    bounds = ([1e-6, 1e-6, 1e-6, 0.1, 0.1], [np.inf, np.inf, np.inf, 50.0, 50.0])
    params, _ = curve_fit(
        bihill_curve,
        np.asarray(times, dtype=float),
        np.asarray(power, dtype=float),
        p0=guess,
        bounds=bounds,
        maxfev=20000,
    )
    return params


def build_month_models(
    data: InputData,
    latitude_deg: float = LATITUDE_DEG,
    day_of_year: np.ndarray = DAY_OF_YEAR,
    reference_month_index: int = 4,
) -> list[MonthModel]:
    sunrise, sunset = sunrise_sunset_solar_time(latitude_deg, day_of_year)

    ref_sunrise = sunrise[reference_month_index]
    ref_sunset = sunset[reference_month_index]
    ref_irradiance = data.monthly_irradiance[reference_month_index]

    models: list[MonthModel] = []
    for idx, day in enumerate(day_of_year):
        stretch = (sunset[idx] - sunrise[idx]) / (ref_sunset - ref_sunrise)
        mapped_times = sunrise[idx] + (data.baseline_times - ref_sunrise) * stretch
        irradiance_scale = data.monthly_irradiance[idx] / ref_irradiance
        mapped_power = irradiance_scale * data.baseline_power
        params = fit_bihill_curve(mapped_times, mapped_power)
        models.append(
            MonthModel(
                month=int(data.month_labels[idx]),
                day_of_year=int(day),
                sunrise=float(sunrise[idx]),
                sunset=float(sunset[idx]),
                fit_params=params,
                fit_times=mapped_times,
                fit_power=mapped_power,
            )
        )

    return models
