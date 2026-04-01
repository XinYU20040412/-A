# 华中杯 A 题 | 太阳板姿态优化 Showcase

<p align="center">
  <img alt="python" src="https://img.shields.io/badge/Python-3.10+-0ea5e9?style=for-the-badge&logo=python&logoColor=white">
  <img alt="algorithm" src="https://img.shields.io/badge/Optimization-GA%20%2B%20BiHill-10b981?style=for-the-badge">
  <img alt="visual" src="https://img.shields.io/badge/GitHub%20Cover-Dynamic%20GIF-f97316?style=for-the-badge">
  <img alt="result" src="https://img.shields.io/badge/Winter%20Mean%20Energy-4536.27-06b6d4?style=for-the-badge">
</p>

> 目标：代码推送到 GitHub 后，访问首页即可看到动态封面、核心结果、论文直达、模块直达，不跑代码也能快速理解工作价值。

## 首页封面动图

<p align="center">
  <img src="assets/cover/cover_showcase.gif" alt="cover gif" width="92%">
</p>

## 无需运行，直接看结果

<p align="center">
  <img src="results/figures/monthly_dashboard.png" alt="monthly dashboard" width="92%">
</p>

| 指标 | 数值 | 说明 |
|---|---:|---|
| 冬季最优水平角 gamma | -5.78 deg | 来自 12/1/2 月平均能量优化 |
| 冬季最优仰角 beta | 53.08 deg | 同上 |
| 冬季平均能量 | 4536.27 | 来自结果表 |

结果表直达：

- [月度优化结果 CSV](results/tables/monthly_optimization.csv)
- [冬季优化结果 CSV](results/tables/winter_optimization.csv)

## 论文与成果一键跳转

- [A题论文 PDF](A题/A题.pdf)
- [论文附录 DOCX](论文/附录.docx)
- [可视化总览图](results/figures/monthly_dashboard.png)
- [封面 GIF](assets/cover/cover_showcase.gif)

## 模块代码一键跳转

主运行入口：

- [一键运行脚本](scripts/run_showcase.py)

核心模块：

- [配置与路径管理](src/hzcup_showcase/config.py)
- [数据读取与校验](src/hzcup_showcase/data.py)
- [太阳几何模型](src/hzcup_showcase/solar_geometry.py)
- [BiHill 拟合模型](src/hzcup_showcase/models.py)
- [遗传算法优化器](src/hzcup_showcase/optimizer.py)
- [问题二/三分析与目标函数](src/hzcup_showcase/analysis.py)
- [静态图与 GIF 可视化](src/hzcup_showcase/visualization.py)

## 目录分区逻辑

```text
华中杯A题/
├─ A题/                    # 原始题目附件与PDF
├─ 论文/                   # 论文补充材料
├─ src/hzcup_showcase/     # 核心算法模块
├─ scripts/                # 一键执行入口
├─ data/raw/               # 原始输入数据
├─ results/                # 结果表与图
├─ assets/cover/           # GitHub 首页动态封面
├─ docs/                   # 架构与优化说明
├─ 正经结果代码/            # 历史参赛版本留档
└─ 试验/                   # 探索性实验脚本
```

## 快速复现

```bash
pip install -r requirements.txt
python scripts/run_showcase.py
```

## 文档导航

- [架构说明](docs/architecture.md)
- [优化策略说明](docs/optimization_notes.md)
- [GitHub展示说明](docs/github_showcase.md)
- [源码子包说明](src/hzcup_showcase/README.md)

## 说明

- 所有目录均已配置 README，便于外部读者按分区快速理解项目。
- 原始脚本保留用于对照，优化版统一在 src 与 scripts 内维护。
