脚本清单与用途

以下列出仓库中常见脚本、批处理文件及其建议用途/参数：

根目录脚本（说明）

- `main.py`
  - 用途：单次预测（默认配置下运行一次预测流程并写入结果）。
  - 使用：`python main.py`

- `run_continuous.py`
  - 用途：持续运行预测（可与调度器/任务管理器结合，每 X 分钟触发一次）。
  - 使用：`python run_continuous.py`

- `monitor_system.py`
  - 用途：收集系统运行状况、日志轮询、异常上报。
  - 使用：`python monitor_system.py`

训练相关

- `train_with_args.py`
  - 用途：Python 版本的训练入口，支持命令行参数指定训练 symbols、timeframes 等。
  - 示例：`python train_with_args.py --symbol BTCUSDT --timeframe 15m`

- Windows 批处理（建议移动到 `scripts/train/`）
  - `train_all.bat`：按预设配置训练全部模型
  - `train_clean.bat`：清理训练缓存/中间文件
  - `train_combined.bat`：组合训练多个数据源或币种
  - `train_force.bat`：强制重新训练（覆盖已有模型）
  - `train_menu.bat`：交互式选择训练参数的批处理菜单

推荐整理与使用习惯

1. 把脚本按用途分类到 `scripts/` 子目录（例如 `scripts/train/`, `scripts/run/`）。
2. 为复杂脚本添加 `--help` 或 README 说明，明确必须参数与默认行为。
3. 在批处理或 PowerShell 脚本中加入虚拟环境激活示例，确保在正确的 Python 环境中运行。

示例（PowerShell 快速启动命令）

```powershell
# 激活虚拟环境并运行持续服务
.\.venv\Scripts\Activate.ps1; python run_continuous.py
```

若需要，我可以把这些批处理文件移动到 `scripts/` 并把 README 中的调用路径一并更新（需要你确认是否允许我在仓库中移动/重命名文件）。