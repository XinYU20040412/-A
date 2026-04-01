# 架构说明（优化版）

## 1. 分层设计

- 数据层：`data.py`
- 数学模型层：`solar_geometry.py` + `models.py`
- 优化层：`optimizer.py` + `analysis.py`
- 展示层：`visualization.py`
- 编排层：`scripts/run_showcase.py`

## 2. 为什么这样拆分

原始代码的主要问题是“一个脚本做所有事”。这种方式会导致：

- 变量命名冲突、函数重复定义。
- 难以定位错误。
- 无法快速替换优化算法或绘图方案。

优化后每层职责单一：

- 改目标函数，不影响绘图代码。
- 改可视化主题，不影响建模求解。
- 复用优化器到其他题目时，只需更换 `analysis` 中的目标函数。

## 3. 可扩展性

- 可以将 `optimizer.py` 替换为 PSO/DE/CMA-ES。
- 可以增加 `notebooks/` 做论文图复现实验。
- 可以引入 `pytest` 为核心模型添加单元测试。
