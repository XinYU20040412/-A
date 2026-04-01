from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import (
    AFTERNOON_THRESHOLD,
    AHP_MATRIX,
    LATITUDE_DEG,
    MORNING_THRESHOLD,
    WINTER_MONTH_INDEX,
)
from .models import MonthModel, bihill_curve
from .optimizer import GAConfig, GAResult, genetic_optimize
from .solar_geometry import incidence_cosine, solar_altitude_azimuth_rad, sun_vector_local


def _to_angles_rad(x: np.ndarray) -> tuple[float, float]:
    gamma_deg = float(x[0])
    beta_deg = float(x[1])
    return np.deg2rad(gamma_deg), np.deg2rad(beta_deg)


def _power_curve_for_month(
    model: MonthModel,
    gamma_deg: float,
    beta_deg: float,
    n_samples: int = 280,
) -> tuple[np.ndarray, np.ndarray]:
    times = np.linspace(model.sunrise, model.sunset, n_samples)
    altitude, azimuth = solar_altitude_azimuth_rad(LATITUDE_DEG, model.day_of_year, times)
    sun_vectors = sun_vector_local(altitude, azimuth)
    gamma_rad, beta_rad = np.deg2rad(gamma_deg), np.deg2rad(beta_deg)
    incidence = incidence_cosine(sun_vectors, gamma_rad, beta_rad)

    base_power = bihill_curve(times, *model.fit_params)
    output_power = np.clip(base_power * incidence, 0.0, None)
    return times, output_power


def _day_energy(model: MonthModel, gamma_deg: float, beta_deg: float) -> float:
    times, output_power = _power_curve_for_month(model, gamma_deg, beta_deg)
    return float(np.trapz(output_power, times))


def _threshold_duration(
    times: np.ndarray,
    power: np.ndarray,
    threshold: float,
    start: float,
    end: float,
) -> float:
    mask = (times >= start) & (times <= end)
    if not np.any(mask):
        return 0.0
    t = times[mask]
    p = power[mask]
    if p.size < 2:
        return 0.0

    duration = 0.0
    for i in range(p.size - 1):
        p0 = p[i] - threshold
        p1 = p[i + 1] - threshold
        dt = t[i + 1] - t[i]
        if p0 >= 0 and p1 >= 0:
            duration += dt
        elif p0 * p1 < 0:
            cross = t[i] + dt * (abs(p0) / (abs(p0) + abs(p1)))
            if p0 > 0:
                duration += cross - t[i]
            else:
                duration += t[i + 1] - cross
    return duration


def compute_ahp_weights(matrix: np.ndarray = AHP_MATRIX) -> np.ndarray:
    m = np.asarray(matrix, dtype=float)
    am = (m / np.sum(m, axis=0, keepdims=True)).mean(axis=1)
    gm = np.prod(m, axis=1) ** (1.0 / m.shape[0])
    gm = gm / gm.sum()
    eigvals, eigvecs = np.linalg.eig(m)
    idx = int(np.argmax(np.real(eigvals)))
    ev = np.real(eigvecs[:, idx])
    ev = ev / ev.sum()
    weights = (am + gm + ev) / 3.0
    return weights / np.sum(weights)


@dataclass(frozen=True)
class WinterOptimizationResult:
    gamma_deg: float
    beta_deg: float
    objective: float
    fitness_history: np.ndarray
    population_best_angles: np.ndarray
    winter_months: np.ndarray


@dataclass(frozen=True)
class MonthlyOptimizationResult:
    month: int
    gamma_deg: float
    beta_deg: float
    energy: float
    morning_hours: float
    afternoon_hours: float
    objective: float
    history: np.ndarray


def optimize_winter_energy(models: list[MonthModel], config: GAConfig | None = None) -> WinterOptimizationResult:
    cfg = GAConfig(generations=90, pop_size=90, seed=2026) if config is None else config
    winter_models = [models[i] for i in WINTER_MONTH_INDEX]

    def objective(x: np.ndarray) -> float:
        gamma_deg, beta_deg = float(x[0]), float(x[1])
        energies = [_day_energy(model, gamma_deg, beta_deg) for model in winter_models]
        return float(np.mean(energies))

    bounds = np.array([[-90.0, 90.0], [0.0, 90.0]], dtype=float)
    result: GAResult = genetic_optimize(objective, bounds, cfg)
    return WinterOptimizationResult(
        gamma_deg=float(result.best_x[0]),
        beta_deg=float(result.best_x[1]),
        objective=float(result.best_fitness),
        fitness_history=result.history_best_fitness,
        population_best_angles=result.history_best_x,
        winter_months=np.array([m.month for m in winter_models], dtype=int),
    )


def optimize_monthly_multiobjective(
    models: list[MonthModel],
    weights: np.ndarray | None = None,
    config: GAConfig | None = None,
) -> list[MonthlyOptimizationResult]:
    w = compute_ahp_weights() if weights is None else np.asarray(weights, dtype=float)
    w = w / w.sum()

    cfg = GAConfig(generations=70, pop_size=72, seed=2048) if config is None else config
    bounds = np.array([[-90.0, 90.0], [0.0, 90.0]], dtype=float)

    output: list[MonthlyOptimizationResult] = []
    for model in models:

        def objective(x: np.ndarray) -> float:
            gamma_deg, beta_deg = float(x[0]), float(x[1])
            times, power = _power_curve_for_month(model, gamma_deg, beta_deg)
            energy = float(np.trapz(power, times))
            morning = _threshold_duration(times, power, MORNING_THRESHOLD, model.sunrise, 12.0)
            afternoon = _threshold_duration(times, power, AFTERNOON_THRESHOLD, 12.0, model.sunset)
            return w[0] * morning * 600.0 + w[1] * afternoon * 600.0 + w[2] * energy

        result = genetic_optimize(objective, bounds, cfg)
        gamma_best, beta_best = float(result.best_x[0]), float(result.best_x[1])
        times, power = _power_curve_for_month(model, gamma_best, beta_best)
        energy = float(np.trapz(power, times))
        morning = _threshold_duration(times, power, MORNING_THRESHOLD, model.sunrise, 12.0)
        afternoon = _threshold_duration(times, power, AFTERNOON_THRESHOLD, 12.0, model.sunset)

        output.append(
            MonthlyOptimizationResult(
                month=model.month,
                gamma_deg=gamma_best,
                beta_deg=beta_best,
                energy=energy,
                morning_hours=morning,
                afternoon_hours=afternoon,
                objective=float(result.best_fitness),
                history=result.history_best_fitness,
            )
        )

    return output


def monthly_results_to_dataframe(results: list[MonthlyOptimizationResult]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "month": [r.month for r in results],
            "gamma_deg": [r.gamma_deg for r in results],
            "beta_deg": [r.beta_deg for r in results],
            "energy": [r.energy for r in results],
            "morning_hours": [r.morning_hours for r in results],
            "afternoon_hours": [r.afternoon_hours for r in results],
            "objective": [r.objective for r in results],
        }
    )


def build_animation_frames_from_history(
    winter_result: WinterOptimizationResult,
    monthly_df: pd.DataFrame,
) -> list[dict[str, np.ndarray]]:
    hist = winter_result.fitness_history
    angle_hist = winter_result.population_best_angles
    frames: list[dict[str, np.ndarray]] = []

    for end in range(2, len(hist) + 1):
        frames.append(
            {
                "fitness_x": np.arange(1, end + 1),
                "fitness_y": hist[:end],
                "angles": angle_hist[:end],
                "monthly_table": monthly_df.to_numpy(),
            }
        )
    return frames
