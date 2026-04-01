from __future__ import annotations

import numpy as np


def solar_declination_deg(day_of_year: np.ndarray | int) -> np.ndarray:
    day = np.asarray(day_of_year, dtype=float)
    return 23.45 * np.sin(np.deg2rad(360.0 * (day + 284.0) / 365.0))


def sunrise_sunset_solar_time(latitude_deg: float, day_of_year: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    latitude_rad = np.deg2rad(latitude_deg)
    declination_rad = np.deg2rad(solar_declination_deg(day_of_year))

    omega0 = np.arccos(np.clip(-np.tan(latitude_rad) * np.tan(declination_rad), -1.0, 1.0))
    daylight_hours = 2.0 * np.rad2deg(omega0) / 15.0
    sunrise = 12.0 - daylight_hours / 2.0
    sunset = 12.0 + daylight_hours / 2.0
    return sunrise, sunset


def solar_altitude_azimuth_rad(
    latitude_deg: float,
    day_of_year: int,
    solar_times: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    latitude_rad = np.deg2rad(latitude_deg)
    declination_rad = np.deg2rad(solar_declination_deg(day_of_year))

    t = np.asarray(solar_times, dtype=float)
    omega = np.deg2rad(15.0 * (t - 12.0))

    sin_altitude = (
        np.sin(latitude_rad) * np.sin(declination_rad)
        + np.cos(latitude_rad) * np.cos(declination_rad) * np.cos(omega)
    )
    altitude = np.arcsin(np.clip(sin_altitude, -1.0, 1.0))

    cos_azimuth = (
        np.sin(declination_rad) - np.sin(altitude) * np.sin(latitude_rad)
    ) / (np.cos(altitude) * np.cos(latitude_rad) + 1e-12)
    azimuth = np.arccos(np.clip(cos_azimuth, -1.0, 1.0))
    azimuth = np.where(t >= 12.0, 2.0 * np.pi - azimuth, azimuth)

    return altitude, azimuth


def sun_vector_local(altitude_rad: np.ndarray, azimuth_rad: np.ndarray) -> np.ndarray:
    cos_alt = np.cos(altitude_rad)
    x = -np.cos(azimuth_rad) * cos_alt
    y = np.sin(azimuth_rad) * cos_alt
    z = np.sin(altitude_rad)
    return np.column_stack((x, y, z))


def panel_normal_vector(gamma_rad: float, beta_rad: float) -> np.ndarray:
    return np.array(
        [
            np.cos(gamma_rad) * np.sin(beta_rad),
            np.sin(gamma_rad) * np.sin(beta_rad),
            np.cos(beta_rad),
        ],
        dtype=float,
    )


def incidence_cosine(sun_vectors: np.ndarray, gamma_rad: float, beta_rad: float) -> np.ndarray:
    normal = panel_normal_vector(gamma_rad, beta_rad)
    return np.clip(sun_vectors @ normal, 0.0, None)
