from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np


@dataclass(frozen=True)
class GAConfig:
    pop_size: int = 72
    generations: int = 80
    crossover_rate: float = 0.85
    mutation_rate: float = 0.12
    mutation_scale: float = 0.08
    tournament_size: int = 4
    elite_size: int = 2
    seed: int = 42


@dataclass(frozen=True)
class GAResult:
    best_x: np.ndarray
    best_fitness: float
    history_best_fitness: np.ndarray
    history_best_x: np.ndarray


def _tournament_pick(
    rng: np.random.Generator,
    population: np.ndarray,
    scores: np.ndarray,
    tournament_size: int,
) -> np.ndarray:
    idx = rng.integers(0, population.shape[0], size=tournament_size)
    winner = idx[np.argmax(scores[idx])]
    return population[winner]


def genetic_optimize(
    objective: Callable[[np.ndarray], float],
    bounds: np.ndarray,
    config: GAConfig,
) -> GAResult:
    bounds = np.asarray(bounds, dtype=float)
    lower = bounds[:, 0]
    upper = bounds[:, 1]
    dim = bounds.shape[0]

    rng = np.random.default_rng(config.seed)
    population = rng.uniform(lower, upper, size=(config.pop_size, dim))

    history_fitness = np.zeros(config.generations, dtype=float)
    history_best_x = np.zeros((config.generations, dim), dtype=float)

    global_best_x = population[0].copy()
    global_best_fitness = -np.inf

    for generation in range(config.generations):
        scores = np.array([objective(individual) for individual in population], dtype=float)
        order = np.argsort(scores)[::-1]
        population = population[order]
        scores = scores[order]

        if scores[0] > global_best_fitness:
            global_best_fitness = float(scores[0])
            global_best_x = population[0].copy()

        history_fitness[generation] = float(scores[0])
        history_best_x[generation] = population[0]

        next_population = [population[i].copy() for i in range(min(config.elite_size, config.pop_size))]

        while len(next_population) < config.pop_size:
            parent1 = _tournament_pick(rng, population, scores, config.tournament_size)
            parent2 = _tournament_pick(rng, population, scores, config.tournament_size)

            if rng.random() < config.crossover_rate:
                alpha = rng.random(dim)
                child1 = alpha * parent1 + (1.0 - alpha) * parent2
                child2 = alpha * parent2 + (1.0 - alpha) * parent1
            else:
                child1 = parent1.copy()
                child2 = parent2.copy()

            for child in (child1, child2):
                mutate_mask = rng.random(dim) < config.mutation_rate
                noise = rng.normal(0.0, config.mutation_scale, size=dim) * (upper - lower)
                child = np.where(mutate_mask, child + noise, child)
                child = np.clip(child, lower, upper)
                next_population.append(child)
                if len(next_population) >= config.pop_size:
                    break

        population = np.asarray(next_population, dtype=float)

    return GAResult(
        best_x=global_best_x,
        best_fitness=global_best_fitness,
        history_best_fitness=history_fitness,
        history_best_x=history_best_x,
    )
