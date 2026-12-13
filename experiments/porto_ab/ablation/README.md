# 消融实验 · ablation

在同一冻结权重和同一观测输入上验证各模块。以下为计划 case_id，每项对应一个同名 JSON。所有单次方法维持每个有效点一次预测，除明确标注外关闭拒判。

| case_id | 掩码 | 校准 | 对照目的 |
| --- | --- | --- | --- |
| base | random | global | 均衡随机基准 |
| a_only | random | length_gap | A 的独立作用 |
| b_only | context | global | B 的独立作用 |
| ab | context | length_gap | 联合作用 |
| length_only | random | length | 增加缺口信息的作用 |
| cyclic | cyclic | global | B 与简单循环比较 |
| cyclic_a | cyclic | length_gap | A+B 与简单循环加校准比较 |
| block | block | global | 连续块遮挡对照 |

E03 固定 global，只改变分组。E04 使用前四行做两因素对照。另设 reject_missing、reject_margin、reject_disagreement 三种高预算实验，共用五次评分和平均分判定，比较相同覆盖率。完整方法若与 comparison/ours_ab 的配置和输入完全一致，按清单引用同一份结果。

示例输出为 outputs/porto_ab/pilot01/ablation/a_only/seed1234_r01/。修改 A 时只更新相关配置，评估受影响的 a_only、ab、cyclic_a 等组合，保留旧结果。

目录权限、重跑和汇总规则见 [S009](../../../specs/009-layout-and-updates.md)。
