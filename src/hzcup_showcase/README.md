# hzcup_showcase 子包说明

该子包是华中杯A题优化版的核心实现。

## 文件功能

- `config.py`：模型常量、阈值与路径配置。
- `data.py`：读取并校验输入数据。
- `solar_geometry.py`：太阳几何计算与向量变换。
- `models.py`：BiHill 拟合与月度参数模型。
- `optimizer.py`：通用遗传算法（实数编码）。
- `analysis.py`：问题二与问题三目标函数和优化流程。
- `visualization.py`：静态图与封面 GIF 生成。

## 输入输出关系

- 输入：`data/raw/附件.xlsx`
- 输出：由脚本统一写入 `results/` 与 `assets/cover/`

## 二次开发建议

- 想替换优化算法：优先替换 `optimizer.py`。
- 想调整目标函数：优先修改 `analysis.py`。
- 想换视觉风格：在 `visualization.py` 统一改样式。
