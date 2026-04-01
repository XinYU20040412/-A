# scripts 目录说明

## `run_showcase.py`

一键执行完整流程：

1. 读取附件数据。
2. 完成月度 BiHill 拟合。
3. 运行冬季平均能量优化（问题二导向）。
4. 运行12个月多目标优化（问题三导向）。
5. 输出结果表格、静态图和封面 GIF。

## 用法

在项目根目录执行：

```bash
python scripts/run_showcase.py
```

可选参数：

```bash
python scripts/run_showcase.py --project-root .
```

## 输出位置

- 表格：`results/tables/`
- 静态图：`results/figures/`
- 封面 GIF：`assets/cover/`
