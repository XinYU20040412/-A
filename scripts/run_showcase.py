from __future__ import annotations

import argparse
import importlib
from pathlib import Path
import sys

import matplotlib
import pandas as pd

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


analysis = importlib.import_module("hzcup_showcase.analysis")
config = importlib.import_module("hzcup_showcase.config")
data_mod = importlib.import_module("hzcup_showcase.data")
models = importlib.import_module("hzcup_showcase.models")
viz = importlib.import_module("hzcup_showcase.visualization")


def run(project_root: Path) -> None:
    paths = config.ProjectPaths.from_root(project_root)
    paths.ensure()

    data = data_mod.load_input_data(paths.data_excel)
    month_models = models.build_month_models(data)

    winter_result = analysis.optimize_winter_energy(month_models)
    monthly_result = analysis.optimize_monthly_multiobjective(month_models)

    monthly_df = analysis.monthly_results_to_dataframe(monthly_result)
    monthly_csv = paths.tables_dir / "monthly_optimization.csv"
    monthly_df.to_csv(monthly_csv, index=False, encoding="utf-8-sig")

    winter_df = pd.DataFrame(
        {
            "best_gamma_deg": [winter_result.gamma_deg],
            "best_beta_deg": [winter_result.beta_deg],
            "winter_mean_energy": [winter_result.objective],
            "winter_months": ["/".join(map(str, winter_result.winter_months.tolist()))],
        }
    )
    winter_df.to_csv(paths.tables_dir / "winter_optimization.csv", index=False, encoding="utf-8-sig")

    dashboard_png = paths.figures_dir / "monthly_dashboard.png"
    viz.save_static_dashboard(monthly_df, dashboard_png)

    cover_gif = paths.cover_dir / "cover_showcase.gif"
    viz.save_cover_gif(
        fitness_history=winter_result.fitness_history,
        best_angles_history=winter_result.population_best_angles,
        monthly_df=monthly_df,
        output_path=cover_gif,
        fps=12,
    )

    print("[OK] monthly csv:", monthly_csv)
    print("[OK] dashboard:", dashboard_png)
    print("[OK] cover gif:", cover_gif)
    print(
        "[SUMMARY] winter best gamma={:.2f}, beta={:.2f}, mean_energy={:.2f}".format(
            winter_result.gamma_deg,
            winter_result.beta_deg,
            winter_result.objective,
        )
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run HZCup A showcase optimization and visualization pipeline.")
    parser.add_argument(
        "--project-root",
        type=Path,
        default=ROOT,
        help="Project root directory. Defaults to script parent project.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(args.project_root.resolve())
