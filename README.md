# 加密货币趋势预测系统

这是一个基于机器学习的加密货币趋势预测系统，支持多币种、多时间帧（15m / 30m / 1h）的自动预测与持续学习。

主要功能

- 多币种：例如 `BTCUSDT`, `ETHUSDT`, `BNBUSDT`, `SOLUSDT` 等
- 多时间帧：`15m`, `30m`, `1h`
- 使用基于随机森林的模型（训练/验证/导出为 `joblib`）
- 自动特征工程（技术指标：MACD, RSI, ATR, OBV 等）
- 周期性运行与系统监控脚本
- 日志与预测结果保存（`logs/`, `prediction_results/`）

快速开始

1) 创建并激活虚拟环境（推荐）

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2) 安装依赖

```powershell
pip install -r requirements.txt
```

3) 单次预测（命令行）

```powershell
python main.py
```

4) 持续运行（例如放在调度器或后台运行，每 30 分钟执行一次）

```powershell
python run_continuous.py
```

5) 系统监控

```powershell
python monitor_system.py
```

项目结构（概要）

- `main.py`：单次预测入口
- `run_continuous.py`：持续运行入口（轮询或定时预测）
- `monitor_system.py`：系统运行状况监控
- `scripts/train/`：训练相关的 Windows 批处理脚本（`train_all.bat`, `train_menu.bat` 等）
- `train_with_args.py`：参数化的 Python 训练入口，保留在仓库根目录用于脚本调用或直接运行
- `config/`：配置（例如 `settings.py`）
- `data/collector.py`：数据采集逻辑
- `features/engineering.py`：特征工程实现
- `models/trainer.py`：模型训练逻辑
- `prediction/engine.py`：预测引擎
- `strategy/trading.py`：交易策略示例（仅示例，不执行真仓）
- `trained_models/`：已训练模型（`.joblib`）
- `prediction_results/`：预测输出（`.json` / `.txt`）
- `logs/`：运行日志及错误信息

推荐文件整理

当前仓库在根目录存在若干训练脚本与入口脚本。建议按用途整理到 `scripts/` 或 `bin/`：

- 将 `train_*.bat` 和 `train_*.py` 放入 `scripts/train/`（或 `scripts/`）
- 将 `main.py`, `run_continuous.py`, `monitor_system.py` 保持在根目录或放入 `app/`（若希望根目录更干净）

（本次提交已新增 `docs/PROJECT_STRUCTURE.md` 与 `docs/SCRIPTS.md`，列出当前文件用途与整理建议。）

训练与模型

- 训练入口：`models/trainer.py`（或通过 `train_with_args.py`）
- 训练输出：`trained_models/` 下的 `*_model.joblib`
- 特征重要性与模型元数据：`trained_models/feature_importance.joblib`, `model_metadata.joblib`

训练示例

```powershell
# 使用交互式菜单（推荐）
.\.venv\Scripts\Activate.ps1; .\scripts\train\train_menu.bat

# 直接通过 Python 脚本运行（根目录下的 `train_with_args.py`）
python train_with_args.py --symbols BTCUSDT ETHUSDT --timeframes 1h --force
```

预测结果与日志

- 预测结果保存在 `prediction_results/`（带时间戳的 `.json` 和 `.txt`）
- 系统日志存放在 `logs/`，错误日志在 `logs/errors/`

注意事项

- 本项目为研究与技术分析工具；不构成投资建议。请在模拟环境充分测试后再进行真实交易。
- 运行前请检查 `config/settings.py` 中的 API key、数据源配置与文件路径。

常见问题（FAQ）

- Q: 如何更新模型？
	- A: 使用训练脚本（参见 `scripts/` 或 `models/trainer.py`），训练完成后将输出 `.joblib` 文件放入 `trained_models/`。
- Q: 如何添加新的币种或时间帧？
	- A: 更新配置 `config/settings.py` 中的 symbol 与 timeframe 列表，并在 `features/` 与 `models/` 中确保对应处理支持。

后续建议

- 将训练脚本集中到 `scripts/` 下，并加上 README 或注释说明每个脚本的用途与参数。
- 添加 CI（如 GitHub Actions）做基础单元测试与代码风格检查。

联系方式与贡献

欢迎提出 Issue 或提交 PR。请在贡献前阅读代码并在 `config/settings.py` 中做好必要的路径与 API 配置。

---
更新：补充了项目结构说明并添加 `docs/` 目录下的辅助说明文件。