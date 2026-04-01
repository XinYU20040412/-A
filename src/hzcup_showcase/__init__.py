"""HZCup A problem showcase toolkit."""

from .analysis import (
    MonthlyOptimizationResult,
    WinterOptimizationResult,
    build_animation_frames_from_history,
    compute_ahp_weights,
    monthly_results_to_dataframe,
    optimize_monthly_multiobjective,
    optimize_winter_energy,
)
from .config import AHP_MATRIX, LATITUDE_DEG, ProjectPaths
from .data import InputData, load_input_data
from .models import MonthModel, build_month_models
from .optimizer import GAConfig

__all__ = [
    "AHP_MATRIX",
    "GAConfig",
    "InputData",
    "LATITUDE_DEG",
    "MonthModel",
    "MonthlyOptimizationResult",
    "ProjectPaths",
    "WinterOptimizationResult",
    "build_animation_frames_from_history",
    "build_month_models",
    "compute_ahp_weights",
    "load_input_data",
    "monthly_results_to_dataframe",
    "optimize_monthly_multiobjective",
    "optimize_winter_energy",
]
