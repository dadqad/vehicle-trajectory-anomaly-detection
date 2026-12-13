# S009 · 目录、单向更新与实验隔离 v1.0

2026-12-13。适用于 [S005 云端交付](005-cloud-and-git.md)、[S008 联合实验](008-porto-ab.md) 和后续实现。与旧示例冲突时以本文件的路径约定为准。目录说明已入库，运行时检查尚待 AB-00 实现。

## 1. 文件归属

所有路径相对仓库根目录。代码和配置从本地经 GitHub 发布到云端。实验数据、训练状态和逐条结果留在云端，禁止反向同步到 Git。不同实验只共享只读输入。

| 路径 | 责任与可写范围 |
| --- | --- |
| specs/、plan.md、tasks.md、research/ | 假设、验收、任务和脱敏论证。修改行为先改规格 |
| 参考内容/ | 资料索引。原始论文与参考仓库副本不入 Git |
| third_party/D2TAD/ | 固定上游快照，A/B 开发不得改源码、默认配置和已有运行目录。更新上游需单独提交、记录版本并重做回放 |
| third_party/D2TAD/data/、outputs/、samples/（均在 D2TAD 下） | 现有云端数据与训练产物。当前训练进程独占写入，新实验只读冻结快照 |
| src/gps_anomaly/reliability/ | 自研公共实现。A 改 calibration.py、selection.py，B 改 masking.py。split.py、views.py、metrics.py 为公共协议，变更需回归 A/B |
| experiments/porto_ab/ | 公共入口 run.py、adapter.py、report.py 及下列三类配置。配置不复制算法，不放权重或 CSV |
| experiments/porto_ab/diagnostics/ | E01、E02 和上游回放的配置与说明 |
| experiments/porto_ab/comparison/ | 不同检测方法的对比配置，每个方法独立一个配置文件 |
| experiments/porto_ab/ablation/ | 同一检测框架的模块开关、E03、E04 和拒判消融配置 |
| tests/ | 测试与小型合成夹具。真实行程及逐行结果禁止入库 |
| outputs/porto_ab/ | 新实验唯一产物根目录，Git 忽略。既有统计 demo 和旧 D2TAD 训练继续使用原路径 |

配置文件约定为 <case_id>.json，至少声明 suite、case_id、protocol_version、detector、mask_strategy、calibration、rejection、repeat_seeds、budget。配置通过相对路径或 CLI 引用运行输入，不写服务器账户、私有路径或凭据。当前各目录 README 给出待实现的 case 清单。

## 2. 运行目录与写入权限

```text
outputs/porto_ab/
├── train_<unique_id>/                    # 新训练，保留 .hydra 与 checkpoints
└── <run_id>/                             # 一批固定来源和观测变体
    ├── manifest.json                     # prepare 创建，记录输入和切分版本
    ├── split/                            # fit、validation、calibration
    ├── views/                            # 可见输入与隔离的评价标签
    ├── diagnostics/<case_id>/<attempt_id>/
    ├── comparison/<case_id>/<attempt_id>/
    ├── ablation/<case_id>/<attempt_id>/
    └── reports/<suite>/<report_id>/      # 汇总时显式列出采用的 attempt
```

- run_id 例如 pilot01。保留 train_ 前缀给训练。切分、来源集合或缺失构造改变时使用新 run_id。固定输入版本允许追加新的实验，禁止改写已完成的 split、views 或旧结果。
- 每次重跑单独创建 attempt_id，例如 seed1234_r01。不同训练种子独立 attempt，内部掩码种子写 repeat_seed 列。例：outputs/porto_ab/pilot01/ablation/a_only/seed1234_r01/。
- 每个 attempt 按阶段保存 manifest.json、resolved_config.json、scores.csv、points.csv、calibration.json、decisions.csv、metrics.csv、report.md 与日志。按需生成，缺项记录原因。manifest 记录代码提交、配置摘要、输入哈希、权重哈希、种子、实际预算、状态和耗时。状态只能从 running 进入 completed 或 failed。失败保留现场，重跑使用新 ID。
- prepare、views、单次实验和汇总分别独占自己的新目录。创建目录用排他语义，冲突即停止。后续阶段显式引用前序 manifest，验证摘要后只写本阶段的新文件。不得扫描最新目录、自动替换同名文件、复用活跃的 checkpoints-meta 或把 latest 当作权重版本。
- 汇总只读取清单指定的 completed 结果。校验数据版本、来源、缺失视图、标签、指标口径与预算。消融额外要求相同训练权重和相同基础参数，除声明的变量外一致。跨模型对比允许不同权重，记录各自训练预算。不同预算分表。汇总只写 reports/，不回填任何单项结果。
- 一个可复用结果只存一次。跨表复用必须引用原始 manifest 和哈希，不得复制后改名冒充新实验。禁止用上游随机不均衡分组冒充自研均衡 random 基线。

## 3. 单向发布与单项更新

1. 本地按任务提交。文档、仅对比配置、仅消融配置、A、B、公共实现和上游升级分别组织变更。单项更新只暂存目标文件、相关测试与文档。发布前查看 git diff --cached --name-only 和 git diff --cached --check，禁止全目录覆盖上传。
2. 云端正在跑实验时，保持该目录和 Python 环境不变。无需更新时不操作。需同时查看新版时，在独立的新目录检出指定提交。新副本不会携带忽略的数据、权重或云端本地配置。通过显式只读路径引用已冻结输入。不要在共享环境安装或升级依赖。
3. 空闲工作副本可先执行下列只读差异检查及 fetch。fetch 更新 Git 引用，不改工作文件。若工作区有改动、历史已分叉或差异超出目标范围，保留原目录，另建干净副本核验。不得自动清理、强制重置或用整目录镜像同步。
4. Git 按提交更新。单独更新对比或消融的前提是待接收提交只涉及相应范围及必要文档。若混入其他改动，使用新副本固定完整版本，启动时只选目标 case。禁止在运行目录临时拼接不同版本的脚本和配置。更新公共评分接口时重跑回放和受影响的所有对照，旧结果保留原提交号。

```bash
# 在云端仓库根目录核对，以下命令不更新工作文件
git status --short
git fetch origin main
git log --oneline HEAD..origin/main
git diff --name-status HEAD origin/main
git merge-base --is-ancestor HEAD origin/main
```

仅当副本空闲、工作区干净、最后一条退出码为 0 且差异符合计划时，在该副本执行 git merge --ff-only origin/main。若只改了对比配置，只启动 comparison 的目标 case，不触发 ablation、数据生成或训练。云端结果备份另行管理，Git 忽略规则不提供备份或写保护。

## 4. AB-00 实现与验收

计划在 experiments/porto_ab/paths.py 实现路径构造和排他创建，tests/test_ab_paths.py 用临时目录验证。只接受三类 suite，标识符限字母、数字、下划线和短横线。拒绝空值、绝对路径、路径分隔符、父级穿越及指向输出根之外的符号链接。只读输入与可写输出解析到不同目录。

| 检查 | 验收条件 |
| --- | --- |
| 同名隔离 | 同一 run、case、attempt 在 comparison 与 ablation 下各写哨兵文件，内容互不改变 |
| 单项重跑 | 重跑 a_only 只增加新 attempt，旧 attempt、b_only、comparison、split 和 views 摘要全不变 |
| 并发与失败 | 两个进程同时申请同一路径，仅一个成功。failed 与 running 均不可汇总 |
| 发布范围 | 仅对比配置更新的提交不改消融配置、公共实现、第三方文件或运行产物 |
| 输入保护 | 越界路径在写入前失败，旧训练目录哨兵和冻结权重摘要保持不变 |
| Git 检查 | 三类配置随仓库克隆，根 outputs 和第三方 data、outputs、samples 下的样例产物均被忽略 |

AB-00 路径检查通过后再接入 AB-01。每次实际实现后按 AGENTS.md 记录测试与验证结果。
