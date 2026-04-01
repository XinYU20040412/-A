# src 目录说明

本目录存放华中杯A题优化后的核心代码，采用模块化设计，避免原始脚本中的重复定义与全局变量耦合。

## 子模块

- `hzcup_showcase/config.py`
  - 全局常量与路径对象。
  - 统一管理纬度、月份代表日、AHP矩阵、阈值配置。

- `hzcup_showcase/data.py`
  - 统一读取 `data/raw/附件.xlsx`。
  - 对输入数据做形状校验，避免静默错误。

- `hzcup_showcase/solar_geometry.py`
  - 太阳赤纬、日出日落时间、太阳矢量与入射余弦计算。
  - 所有几何计算向量化，提升性能与稳定性。

- `hzcup_showcase/models.py`
  - BiHill 拟合模型与月度参数构建。
  - 输出每个月的拟合参数及映射后的时间-功率曲线。

- `hzcup_showcase/optimizer.py`
  - 通用遗传算法实现（支持精英保留、锦标赛选择、实数交叉、扰动变异）。

- `hzcup_showcase/analysis.py`
  - 第一/二/三问的核心目标函数封装。
  - 提供冬季优化与月度多目标优化统一接口。

- `hzcup_showcase/visualization.py`
  - 生成静态四合图与 GitHub 封面 GIF。
  - 配置深色高对比视觉风格，突出展示感。

## 设计原则

- 可复现：所有路径改为项目相对路径。
- 可组合：数学模型、优化器、绘图解耦。
- 可展示：产物路径固定，便于 README 直接嵌入。
