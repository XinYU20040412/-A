from __future__ import annotations

from pathlib import Path

import imageio.v2 as imageio
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager


def _pick_chinese_font() -> str:
    candidates = [
        "Microsoft YaHei",
        "SimHei",
        "Noto Sans CJK SC",
        "WenQuanYi Zen Hei",
        "Arial Unicode MS",
        "DejaVu Sans",
    ]
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in available:
            return name
    return "DejaVu Sans"


def _set_style() -> None:
    font_name = _pick_chinese_font()
    plt.rcParams.update(
        {
            "font.family": font_name,
            "axes.facecolor": "#0f172a",
            "figure.facecolor": "#020617",
            "savefig.facecolor": "#020617",
            "axes.edgecolor": "#38bdf8",
            "axes.labelcolor": "#e2e8f0",
            "xtick.color": "#cbd5e1",
            "ytick.color": "#cbd5e1",
            "text.color": "#f8fafc",
            "grid.color": "#334155",
            "grid.alpha": 0.35,
            "axes.grid": True,
        }
    )


def save_static_dashboard(monthly_df: pd.DataFrame, output_path: Path) -> None:
    _set_style()
    months = monthly_df["month"].to_numpy()

    fig, axes = plt.subplots(2, 2, figsize=(14, 10), dpi=160)
    ax1, ax2, ax3, ax4 = axes.flatten()

    ax1.plot(months, monthly_df["gamma_deg"], color="#22d3ee", marker="o", linewidth=2.0)
    ax1.set_title("水平角优化轨迹")
    ax1.set_xlabel("月份")
    ax1.set_ylabel("角度 (deg)")

    ax2.plot(months, monthly_df["beta_deg"], color="#f97316", marker="D", linewidth=2.0)
    ax2.set_title("仰角优化轨迹")
    ax2.set_xlabel("月份")
    ax2.set_ylabel("角度 (deg)")

    ax3.bar(months, monthly_df["energy"], color="#10b981", alpha=0.85)
    ax3.set_title("月度最优日能量")
    ax3.set_xlabel("月份")
    ax3.set_ylabel("能量 (相对积分)")

    ax4.plot(months, monthly_df["morning_hours"], label="上午>=150W", color="#eab308", linewidth=2.0)
    ax4.plot(months, monthly_df["afternoon_hours"], label="下午>=100W", color="#a78bfa", linewidth=2.0)
    ax4.set_title("效率时长")
    ax4.set_xlabel("月份")
    ax4.set_ylabel("小时")
    ax4.legend(frameon=False)

    fig.suptitle("华中杯A题 | 太阳板姿态优化总览", fontsize=18, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.98])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path)
    plt.close(fig)


def save_cover_gif(
    fitness_history: np.ndarray,
    best_angles_history: np.ndarray,
    monthly_df: pd.DataFrame,
    output_path: Path,
    fps: int = 12,
) -> None:
    _set_style()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    frame_stride = max(1, len(fitness_history) // 45)
    indexes = list(range(2, len(fitness_history) + 1, frame_stride))
    if indexes[-1] != len(fitness_history):
        indexes.append(len(fitness_history))

    frames = []
    months = monthly_df["month"].to_numpy()

    for end in indexes:
        fig = plt.figure(figsize=(13.5, 7.5), dpi=140)
        gs = fig.add_gridspec(2, 3, width_ratios=[1.5, 1.0, 1.0], height_ratios=[1, 1])

        ax_main = fig.add_subplot(gs[:, 0])
        ax_ang = fig.add_subplot(gs[0, 1])
        ax_energy = fig.add_subplot(gs[1, 1])
        ax_month = fig.add_subplot(gs[:, 2])

        x = np.arange(1, end + 1)
        y = fitness_history[:end]
        ax_main.plot(x, y, color="#22d3ee", linewidth=2.5)
        ax_main.fill_between(x, y, y.min(), color="#0891b2", alpha=0.2)
        ax_main.scatter([x[-1]], [y[-1]], color="#f43f5e", s=60)
        ax_main.set_title("冬季平均能量优化进度")
        ax_main.set_xlabel("遗传代数")
        ax_main.set_ylabel("适应度")

        ang = best_angles_history[:end]
        ax_ang.plot(x, ang[:, 0], color="#f97316", label="gamma", linewidth=2.0)
        ax_ang.plot(x, ang[:, 1], color="#a78bfa", label="beta", linewidth=2.0)
        ax_ang.set_title("最优姿态演化")
        ax_ang.legend(frameon=False, loc="upper left")

        ax_energy.bar(months, monthly_df["energy"], color="#10b981", alpha=0.85)
        ax_energy.set_title("12个月能量分布")
        ax_energy.set_xlabel("月份")

        ax_month.axis("off")
        info = (
            "HZCUP A SHOWCASE\n\n"
            f"Best gamma: {best_angles_history[end - 1, 0]:.2f} deg\n"
            f"Best beta : {best_angles_history[end - 1, 1]:.2f} deg\n"
            f"Fitness   : {fitness_history[end - 1]:.2f}\n\n"
            "Pipeline:\n"
            "1. Solar geometry\n"
            "2. BiHill fit\n"
            "3. GA optimization\n"
            "4. Multi-objective monthly eval"
        )
        ax_month.text(
            0.02,
            0.95,
            info,
            va="top",
            ha="left",
            fontsize=11,
            family="monospace",
            bbox={"facecolor": "#111827", "edgecolor": "#22d3ee", "boxstyle": "round,pad=0.7"},
        )

        fig.tight_layout()
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        image = rgba[:, :, :3].copy()
        frames.append(image)
        plt.close(fig)

    imageio.mimsave(output_path, frames, fps=fps, loop=0)
