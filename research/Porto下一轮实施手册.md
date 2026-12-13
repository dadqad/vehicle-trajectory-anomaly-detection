# Porto 下一轮实施手册

2026-12-13 · 从 [任务清单](../tasks.md) 的 AB-00 开始。目标是在单卡 RTX 3090 上复用一份可核查的冻结模型，先得到可追溯的配对分数，再决定是否值得扩大实验。prepare、views 已完成合成样本试跑，其他命令待实现。

## 下一次开发的第一批交付

第一批只做 AB-00 至 AB-04。完成条件为切分可重建、32 个来源组成的 288 条验证输入可追溯、评分回放一致。没有干净权重时先交付 CPU 测试与接口联调记录，标注 GPU 复核待完成。不要在这一步启动 20 万步训练。

| 任务 | 拟新增文件 | 实现与验证 |
| --- | --- | --- |
| AB-00 | experiments/porto_ab/paths.py、tests/test_ab_paths.py | 按 [S009](../specs/009-layout-and-updates.md) 验证路径、并发排他、旧结果只读、分组汇总。目录测试通过再接入数据切分 |
| AB-01 | src/gps_anomaly/reliability/{__init__,split}.py、tests/test_ab_split.py | 输入摘要、分组切分、重载校验。造同源重复和缺失来源样例，验证零交集、全覆盖、固定种子确定、输入变化拒绝复用 |
| AB-02 | reliability/views.py、tests/test_ab_views.py | 复用上游注入逻辑，分离可见输入和评价标签。检查每来源九条、成对掩码一致、删点数准确、全遮和零改动可回溯 |
| AB-03 | reliability/masking.py、tests/test_ab_masking.py | 先实现 random、cyclic、block 和 S007 的边界测试。准备固定分组回放，不提前实现复杂权重搜索 |
| AB-04 | experiments/porto_ab/{run,adapter}.py、tests/test_ab_adapter.py | 在独立进程导入上游，复用 EMA 加载与点评分，保存每点分数、配置摘要和运行开销。CPU 用假 logits 测排名与 Top-K，云端做 B-T5 |
| AB-05 | reliability/calibration.py、tests/test_ab_calibration.py | 实现 A-F1，校准参考保存与加载，锁定分组与样本数，完成所有边界用例 |
| AB-06 | reliability/metrics.py、tests/test_ab_metrics.py | 实现 E01、E02。核查 18,000 条输入对应五次共 90,000 条随机评分记录，分来源统计分歧、碰撞和配对差值 |
| AB-07 | reliability/masking.py、tests/test_ab_masking.py | 实现 B-F2 与 E03，核查目标值单调性、与 cyclic 相同的比例、各方法真实推理成本 |
| AB-08 | reliability/selection.py、experiments/porto_ab/report.py | 实现 E04 和 A-F2。生成四组合、循环对照、等覆盖拒判和失败案例。按 S008 决定保留模块 |

表中 reliability/ 指 src/gps_anomaly/reliability/。保持统计基线可在无 torch 环境运行，NumPy 和 torch 仅在研究入口按需加载。第三方源码保持原样，避免直接导入通用名 data、utils 污染主程序。

## 现有服务器可执行的只读检查

在服务器仓库根目录执行。优先记录真实运行配置，云端 config.yaml 可能已有本地改动，禁止直接覆盖。以下命令不启动训练。

```bash
source /opt/conda/etc/profile.d/conda.sh
conda activate base
cd /home/vehicle-trajectory-anomaly-detection
git status --short
git rev-parse HEAD
python3 -c "import torch,numpy; print(torch.__version__,torch.version.cuda,torch.cuda.is_available(),numpy.__version__)"
nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version --format=csv
cd third_party/D2TAD
sha256sum data/porto/train_data_init.npy
find outputs/porto -type f \( -name '*.pth' -o -path '*/.hydra/config.yaml' \) -print
```

检查选中运行目录下的 .hydra/config.yaml，记录 train_file、valid_file、batch_size、accum、n_iters 和 graph.type。若看到 test_data_init.npy 作验证，只用于联调。上游加载要求检查点的祖先目录包含 .hydra/config.yaml，复制权重时保留该结构。

用户日志记录了 Python 3.10.14、PyTorch 2.3.0、CUDA 12.1、3090 24GB。微批 32 配合 PYTORCH_JIT=0 已跑到 step 20。此前批量 512 出现显存不足，另一次验证出现 TorchScript 报错。上述记录只证明短流程可运行，未验证完整训练、断点恢复、检测表现或峰值显存。作者依赖与实际环境差异需写入 manifest。

## 当前已实现 prepare、views，其余命令待开发

脚本位于仓库根目录下的 experiments/porto_ab/run.py，使用 argparse。约定输入路径相对仓库根目录。prepare 和 views 各建输入目录。replay 或 score 排他创建 attempt，calibrate 对同一 attempt 追加独立校准文件，全部阶段成功后标记 completed。report 只读已完成清单，首次 prepare 创建 run_id，后续按 manifest 校验输入，已完成阶段默认禁止覆盖。以下示例假设已把 CKPT 设为核验后的检查点文件绝对路径。

```bash
export PYTHONPATH="$PWD/src"
export PYTORCH_JIT=0
AB=experiments/porto_ab/run.py
RUN=outputs/porto_ab/pilot01
python3 "$AB" prepare --run "$RUN" --input third_party/D2TAD/data/porto/train_data_init.npy --seed 1234
python3 "$AB" views --run "$RUN" --split validation --sources 32 --seed 2026
```

以下为后续接口草案，请勿执行。

```bash
ATTEMPT=seed1234_r01
python3 "$AB" replay --run "$RUN" --suite diagnostics --case replay --attempt "$ATTEMPT" --checkpoint "$CKPT" --limit 32 --batch-size 8
CASE=(--run "$RUN" --suite diagnostics --case e01_stability --attempt "$ATTEMPT")
python3 "$AB" score "${CASE[@]}" --checkpoint "$CKPT" --method random --seeds 1234 2024 2025 2026 3407 --batch-size 8
python3 "$AB" calibrate "${CASE[@]}" --modes global length length_gap --alpha 0.05
python3 "$AB" report --run "$RUN" --suite diagnostics --manifest "$RUN/diagnostics/e01_stability/$ATTEMPT/manifest.json" --report-id e01_r01
```

prepare 同时写 fit.npy、validation.npy、calibration.npy 到 split/。views 附带生成独立校准视图。score 同时输出 validation 与 calibration 分数，后者不含人工异常。首轮评分批量从 8 开始，记录三组并行带来的实际序列数。若显存不足，先降至 4、2、1，保留失败记录，所有对照使用同一可行批量。扩大到 2,000 个来源时另建 run_id，校验切分哈希一致。示例仅汇总 E01。E02 使用独立 case e02_visibility。E03、E04 按 ablation 目录的 case 清单运行。方法间比较只写 comparison。汇总前检查必需组合齐全。

## 如需重新训练，先完成 AB-01

以下仅为短训练模板，依赖未来生成的切分文件。起始位置为仓库根目录。使用无空格的绝对路径；对训练配置做显式覆盖。单卡每微批 32，累积 16 次，有效批量 512。若改变 accum，训练和评估批量都要核对。100 个配置步仅用于测速，上游循环包括 step 0。

```bash
ROOT="$PWD"
SPLIT="$ROOT/outputs/porto_ab/pilot01/split"
(
  set -eu
  test -s "$SPLIT/fit.npy"
  test -s "$SPLIT/validation.npy"
  cd third_party/D2TAD
  PYTORCH_JIT=0 python3 train.py data.dataset_name=porto graph.type=absorb ngpus=1 \
    data.proto.base_dir="$SPLIT" data.proto.train_file=fit.npy data.proto.valid_file=validation.npy \
    training.batch_size=512 training.accum=16 eval.batch_size=512 \
    training.n_iters=100 training.log_freq=10 training.eval_freq=50 \
    training.snapshot_freq=100 training.snapshot_freq_for_preemption=100 \
    hydra.run.dir="$ROOT/outputs/porto_ab/train_$(date +%Y%m%d_%H%M%S)"
)
```

分开记录普通优化步、验证和写盘时间，再估算更长训练成本。保存一份不可变检查点用于回放。短训练只检验流程，正式权重步数依据验证表现和算力预算另定。

## 每批完成后的检查

1. 从仓库根目录运行 python -m unittest discover -s tests -v，云端激活环境后用 python3。保留退出码、通过数、跳过原因。额外检查 git diff --check、第三方目录是否变化和暂存文件列表。
2. 在 outputs/porto_ab/<run_id>/<suite>/<case_id>/<attempt_id>/report.md 记录提交号、切分哈希、来源隔离级别、实际步数、异常生成方式、显存、吞吐和失败原因。合成样例只作程序验证。
3. 更新 tasks.md 的对应任务与验证证据。若 B-T5 不符，停止方法对比并定位差异。若校准来源不足，保留分数、跳过阈值评价。若仅有测试数据，禁止改用测试集补齐。
4. 第一批结束时交付 32 条上游回放对照、288 条输入计数、零泄漏检查和下一轮耗时估计。正式论文结论等多种子与额外数据核查后再写。
