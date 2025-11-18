此目录包含用于训练模型的批处理脚本与快捷方式。建议通过 `train_with_args.py` 提供的参数化接口进行训练。

可用脚本：

- `train_all.bat`：训练所有模型（默认）
- `train_clean.bat`：清理并重新训练
- `train_combined.bat`：交互式选择币种与时间帧并训练
- `train_force.bat`：强制重新训练
- `train_menu.bat`：交互式菜单入口，调用其他脚本
- `train_symbols.bat`：按币种选择训练
- `train_timeframes.bat`：按时间帧选择训练

运行示例（PowerShell）：

```powershell
.\.venv\Scripts\Activate.ps1; .\scripts\train\train_menu.bat
```

`train_with_args.py` 使用示例（位于仓库根目录）

```powershell
# 训练所有模型（默认）
python train_with_args.py

# 仅训练 BTC 和 ETH 的 1 小时时间框架
python train_with_args.py --symbols BTCUSDT ETHUSDT --timeframes 1h

# 强制重新训练所有模型
python train_with_args.py --force

# 清理已有模型并重新训练
python train_with_args.py --clean

# 显示可用币种与时间框架
python train_with_args.py --list
```

说明：批处理脚本（`.bat`）本质上是调用 `train_with_args.py` 的便捷入口，所以你可以直接运行 Python 脚本或使用这些批处理脚本中的菜单来交互式选择参数。

PowerShell 脚本

本目录同时提供对应的 PowerShell 启动脚本（`.ps1`），更适合在 PowerShell 环境下运行。示例：

```powershell
# 运行交互式菜单（PowerShell）
.\.venv\Scripts\Activate.ps1; .\scripts\train\train_menu.ps1

# 直接运行所有训练（等同于 train_all）
.\.venv\Scripts\Activate.ps1; .\scripts\train\train_all.ps1
```

说明：脚本会尝试在仓库根目录激活 `.venv`（若存在），然后调用根目录下的 `train_with_args.py`。如果你使用 PowerShell，请运行 `.ps1` 版本以获得更好的交互体验。
