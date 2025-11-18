项目结构说明

本文件对仓库中的主要文件与目录做逐项说明，并给出整理建议。

根目录

- `main.py`：单次预测入口，调用预测引擎并将结果写入 `prediction_results/`。
- `run_continuous.py`：定时/循环运行的入口，用于持续预测与模型热更新。
- `monitor_system.py`：系统监控脚本，收集运行状态、错误和资源使用情况。
- `train_with_args.py`：训练脚本的 Python 版本，可传参数定制训练（symbols, timeframes 等）。
- `train_*.bat`, `train_menu.bat`, `train_all.bat`, `train_clean.bat`, `train_combined.bat`, `train_force.bat`：Windows 批处理脚本，用于不同训练模式（建议移动到 `scripts/train/`）。

配置

- `config/`：包含 `settings.py` 等配置文件（API keys、symbols、时间帧、模型路径等）。

数据与特征

- `data/collector.py`：数据拉取/采集逻辑。
- `features/engineering.py`：特征工程实现（计算技术指标等）。

模型与训练

- `models/trainer.py`：训练入口、模型选择、交叉验证与保存模型（输出 `.joblib` 到 `trained_models/`）。
- `trained_models/`：训练后导出的模型文件和元数据，例如 `*_model.joblib`、`feature_importance.joblib`、`model_metadata.joblib`。

预测

- `prediction/engine.py`：负责加载模型、构建特征、生成预测并输出到 `prediction_results/`。
- `prediction_results/`：保存带时间戳的预测文件（`.json` / `.txt`）。

日志与错误

- `logs/`：运行日志。
- `logs/errors/`：错误日志集合，用于排查运行时异常。

策略与示例

- `strategy/trading.py`：示例性交易策略（仅示例演示，用于回测/策略验证，不应直接用于实盘交易）。

其他

- `README.md`：项目总览与快速开始（已更新）。
- `requirements.txt`：Python 依赖列表。

整理建议（非破坏性，逐步优化）

1. 建议新增顶级目录 `scripts/`：把所有批处理、启动脚本和快捷脚本移动到 `scripts/` 或 `scripts/train/`。例如：`scripts/train/train_all.bat`、`scripts/run/run_continuous.ps1`。
2. 若希望代码更模块化，可将入口脚本放入 `app/`（如 `app/main.py`），保留根目录仅作仓库说明文件与部署脚本。
3. 为避免配置泄露，把 API keys 等敏感配置抽取到 `.env` 或外部配置，并在 `config/settings.py` 中读取环境变量。不要将 secrets 提交到仓库。
4. 为每类功能添加单元测试目录 `tests/`，并在 CI 中运行。

以上为当前项目结构的说明与整理建议，可按需执行重构（移动文件、更新引用）。