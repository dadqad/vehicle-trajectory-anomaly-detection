# 对比实验 · comparison

比较不同检测方法。此目录只提交配置和说明，入口与适配器在父目录，算法从 src/ 或固定上游加载。以下为计划配置，尚未实现。

| case_id | 方法 | 用途 |
| --- | --- | --- |
| d2tad_upstream | 上游原始随机分组和 Top-K | 固定版本的离线检测参照，注明是否包含 Trans-Align |
| ours_ab | context 与 length_gap 校准 | 完整候选方法，先关闭拒判，保持覆盖率可比 |
| statistical | 现有统计基线 | 仅在输入、时间信息和切分对齐后纳入，无法对齐时单列 |

每项保存为同名 JSON。新增外部方法须先核实任务、输入和训练条件。使用相同来源、可见信息、异常比例和评价协议。禁止直接引用其他论文的指标代替复跑结果。按 [S008](../../../specs/008-porto-ab.md) 分开报告 AP、召回、FPR、推理时间及显存。

示例输出为 outputs/porto_ab/pilot01/comparison/d2tad_upstream/seed1234_r01/。只更改该方法时使用新 attempt，其他方法不重跑。

目录权限、重跑和汇总规则见 [S009](../../../specs/009-layout-and-updates.md)。
