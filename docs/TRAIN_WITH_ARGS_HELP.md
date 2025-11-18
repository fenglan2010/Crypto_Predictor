`train_with_args.py` 帮助（等同于运行 `python train_with_args.py --help` 的输出摘要）

Description

手动训练加密货币预测模型

Usage

```text
python train_with_args.py [--symbols SYMBOL [SYMBOL ...]] [--timeframes TIMEFRAMES [TIMEFRAMES ...]] [--force] [--clean] [--list]
```

Options

- `--symbols` : 要训练的币种列表，例如: `--symbols BTCUSDT ETHUSDT`
- `--timeframes` : 要训练的时间框架列表，例如: `--timeframes 1h 30m`
- `--force` : 强制重新训练，即使模型状态良好（boolean flag）
- `--clean` : 先清理现有模型，然后重新训练（boolean flag）
- `--list` : 显示可用的币种和时间框架选项

行为说明

- 如果不提供 `--symbols`，脚本会读取 `config/settings.py` 中定义的默认 `SYMBOLS` 列表。
- 如果不提供 `--timeframes`，脚本会读取 `config/settings.py` 中定义的默认 `TIMEFRAMES` 列表。
- `--clean` 会删除 `trained_models/` 目录（若存在），再执行训练流程。
- `--force` 会尝试重置模型的训练时间以强制重新训练。
- 脚本会尝试加载已有模型（`model_trainer.load_models('trained_models')`）；若有加载，会显示已加载的模型数量。

Examples (来自脚本 epilog)

```powershell
# 训练所有币种和时间框架
python train_with_args.py

# 只训练BTC和ETH的1小时数据
python train_with_args.py --symbols BTCUSDT ETHUSDT --timeframes 1h

# 强制重新训练所有模型
python train_with_args.py --force

# 清理并重新训练
python train_with_args.py --clean

# 显示可用选项
python train_with_args.py --list
```

附注

- 批处理脚本（如 `scripts/train/train_menu.bat`）本质上是调用本脚本的便捷入口。
- 运行前请确认已配置 `config/settings.py` 中的 `SYMBOLS`、`TIMEFRAMES` 和必要的 API key（若数据拉取需要）。
- 若需把完整的 `--help` 原始输出捕获（不解析文件），请在可用的 Python 环境中运行：

```powershell
python train_with_args.py --help > docs/train_with_args_help_raw.txt
```

（上面方式会在终端中执行脚本，注意脚本顶部有顶级导入，可能需要安装依赖或设置环境以避免导入错误。）
