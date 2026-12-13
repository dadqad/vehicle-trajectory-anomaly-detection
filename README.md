# 车辆 GPS 异常轨迹检测研究

以 SDD（Specification-Driven Development，规格驱动开发）组织研究：先确定可检验的规格，再实现、验证和记录实验。本项目目前提供数据协议、研究规格和可运行的统计基线；尚未提出经过文献验证的创新方法。

**D2TAD 作者训练、预处理与检测代码已收录到 `third_party/D2TAD/`，一次克隆即可获取，无需另行克隆上游。** 原始版本及验证范围见 [来源说明](third_party/D2TAD/UPSTREAM.md)。

## 目录与更新范围

以 [S009 目录、单向更新与实验隔离](specs/009-layout-and-updates.md) 为准。已有 CPU 端试验版数据准备、独占目录和三种基础分组。暂未接入 GPU 回放。

### Porto 数据准备（空闲副本）

在仓库根目录运行，需要 NumPy。仅加载自己生成且可信的 train_data_init.npy，对象数组使用 pickle。按相同网格序列分组，无法保证原行程或车辆隔离。使用同一环境生成和读取切分文件。已存在的阶段拒绝覆盖。

```bash
python3 experiments/porto_ab/run.py prepare --run outputs/porto_ab/pilot01 --input third_party/D2TAD/data/porto/train_data_init.npy
python3 experiments/porto_ab/run.py views --run outputs/porto_ab/pilot01 --sources 32
```

views/ 下的 validation_inputs.jsonl 和 calibration_inputs.jsonl 是可见输入。对应的标签文件仅用于评价。32 限制验证来源数，校准池每个网格序列组取一条。

### 项目结构

```text
仓库根目录/
├── specs/                          SDD 研究与实现规格
├── plan.md、tasks.md               路线与任务
├── research/、参考内容/             研究记录与论文索引
├── third_party/D2TAD/              固定作者源码，保留云端原训练目录
│   ├── data/                       云端数据，Git 忽略
│   └── outputs/                    原实验权重与日志，Git 忽略
├── src/gps_anomaly/                统计基线
│   └── reliability/                切分、配对输入和基础掩码，A 校准待实现
├── experiments/porto_ab/           计划放公共入口和以下实验配置
│   ├── diagnostics/                上游回放、稳定性、可见性
│   ├── comparison/                 不同方法的对比实验
│   └── ablation/                   固定模型的模块消融
├── tests/                          单元测试与隔离检查
└── outputs/porto_ab/<run_id>/       新实验产物，Git 忽略
    ├── split/、views/               生成后只读的切分与配对输入
    ├── diagnostics/<case_id>/<attempt_id>/
    ├── comparison/<case_id>/<attempt_id>/
    ├── ablation/<case_id>/<attempt_id>/
    └── reports/<suite>/<report_id>/ 按清单汇总
```

- [诊断实验](experiments/porto_ab/diagnostics/README.md)检查原始评分是否一致、同一输入是否稳定。
- [对比实验](experiments/porto_ab/comparison/README.md)比较 D2TAD、完整候选方法及适用的外部基线。
- [消融实验](experiments/porto_ab/ablation/README.md)固定权重，比较基础、仅 A、仅 B、A+B 和简单替代方案。

**云端训练期间保留原工作目录和环境。** 代码与配置由本地经 GitHub 单向发布，云端数据、权重及结果不回传 Git。只更新一项时单独提交相关配置与文档。每次重跑创建新的 attempt_id，例如 ablation/a_only/seed1234_r02。更改公共代码需复核受影响的方法。

## 获取 D2TAD 复现代码

```bash
git clone https://github.com/dadqad/vehicle-trajectory-anomaly-detection.git
cd vehicle-trajectory-anomaly-detection/third_party/D2TAD
```

已克隆时，先按 [S009 单向发布步骤](specs/009-layout-and-updates.md) 检查待更新文件。仅对空闲、干净且差异符合计划的副本执行 `git merge --ff-only origin/main`。Git 按提交更新，无法用普通 pull 只拉一个文件夹。训练中如需新版，请在独立目录检出，原目录保持不动。作者流程见 [D2TAD README](third_party/D2TAD/README.md)。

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

当前主线为 [缺失 GPS 轨迹可靠检测与上下文感知掩码](research/缺失轨迹检测选题核查.md)。下一次开发从 [实施手册](research/Porto下一轮实施手册.md) 的 AB-00 开始。以下均为待实现的研究规格。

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

当前统计基线不使用路网、OD 条件或地图匹配。下一轮先按 S009 完成 AB-00 目录隔离测试，再开始 AB-01 数据切分。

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
