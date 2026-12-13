# 诊断实验 · diagnostics

存放复核和诊断配置。以下为计划 case_id，每个配置单独保存为同名 JSON。

| case_id | 任务 | 验收重点 |
| --- | --- | --- |
| replay | AB-04 上游回放 | 同掩码同权重，32 条输入，逐点对齐 |
| e01_stability | 固定可见输入，改变掩码种子 | 分数标准差、判定分歧、边界效应 |
| e02_visibility | 配对改变追加缺失 | 输入碰撞、异常证据可见程度和分层召回 |

示例输出为 outputs/porto_ab/pilot01/diagnostics/replay/seed1234_r01/。标签引导遮挡仅用于诊断。调试权重与未通过来源核验的数据不能进入正式对比实验。

目录权限、重跑和汇总规则见 [S009](../../../specs/009-layout-and-updates.md)。
