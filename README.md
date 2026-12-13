# 车辆 GPS 异常轨迹检测研究

以 SDD（Specification-Driven Development，规格驱动开发）组织研究：先确定可检验的规格，再实现、验证和记录实验。本项目目前提供数据协议、研究规格和可运行的统计基线；尚未提出经过文献验证的创新方法。

**D2TAD 作者训练、预处理与检测代码已收录到 `third_party/D2TAD/`，一次克隆即可获取，无需另行克隆上游。** 原始版本及验证范围见 [来源说明](third_party/D2TAD/UPSTREAM.md)。

## 获取 D2TAD 复现代码

```bash
git clone https://github.com/dadqad/vehicle-trajectory-anomaly-detection.git
cd vehicle-trajectory-anomaly-detection/third_party/D2TAD
```

如果此前已克隆项目，在项目根目录执行 `git pull --ff-only` 后进入 `third_party/D2TAD`。目录中的 `train.py`、`run_detection.py`、`preprocessing/` 和 `configs/` 均为作者源码。详细上游流程见该目录 README；完整 GPU 复现尚待运行。

## 快速运行

需要 Python >= 3.10，无第三方运行依赖。在项目根目录运行：

```powershell
python -m venv .venv
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
.\.venv\Scripts\python -m gps_anomaly demo --output outputs/demo
.\.venv\Scripts\python -m unittest discover -s tests -v
```

Demo 使用固定随机种子的合成车辆轨迹，仅用于流程验证，不能作为论文结果。会生成训练、测试 CSV、模型和包含逐轨迹分数的结果。

以上方式无需下载构建依赖。也可使用 `pip install -e .` 安装，但需可用的软件源提供 setuptools。以下真实数据命令沿用上述 PowerShell 会话的 PYTHONPATH（输入协议见 `specs/002-data-contract.md`）：

```powershell
python -m gps_anomaly fit --input data/processed/train.csv --model outputs/model.json
python -m gps_anomaly score --input data/processed/test.csv --model outputs/model.json --output outputs/scores.csv
```

`fit` 输入应为训练集中的正常轨迹。阈值只从训练参考分数得到；测试标签不参与特征、模型或阈值计算。分数越高表示越偏离训练参考。

## 研究与开发入口

当前主线为 [缺失 GPS 轨迹可靠检测与上下文感知掩码](research/缺失轨迹检测选题核查.md)。下一次开发从 [实施手册](research/Porto下一轮实施手册.md) 的 AB-01 开始。以下均为待实现的研究规格。

- [S006 · A 可靠检测](specs/006-observation-reliability.md)
- [S007 · B 上下文感知掩码](specs/007-context-masking.md)
- [S008 · Porto 联合实验](specs/008-porto-ab.md)

- `参考内容/README.md`：已收集参考工作的链接、代码与分析笔记。
- `specs/001-research.md`：研究范围、假设和验收标准。
- `specs/002-data-contract.md`：字段、数据质量与切分约束。
- `specs/003-experiments.md`：实验设计与结果报告要求。
- `plan.md`：分阶段实现路线。
- `tasks.md`：已完成与待推进的任务。
- `src/gps_anomaly/`：标准库实现的参考基线。

当前基线不使用路网、OD 条件或地图匹配；稀疏采样、不同车型和不同路线可能导致误报。后续应先选定真实数据及标签定义，再评估条件化或序列模型。

## Linux 云服务器起步

```bash
git clone https://github.com/dadqad/vehicle-trajectory-anomaly-detection.git
cd vehicle-trajectory-anomaly-detection
python3 -m venv .venv
source .venv/bin/activate
export PYTHONPATH="$PWD/src"
python -m unittest discover -s tests -v
python -m gps_anomaly demo --output outputs/demo
```

上述是当前统计基线的运行入口。D2TAD 作者实现见 `third_party/D2TAD/`，自研 GPU 方法尚未实现，云端训练尚未验证。云端目标为单卡 RTX 3090 24GB。数据、模型权重、论文 PDF 和参考目录中的嵌套仓库副本不随 Git 上传，参考资料说明中的本地附件需按原始来源另行获取。
