# 初始验证记录

日期：2026-12-12。环境：Windows PowerShell、Python 3.13.9；项目本地 .venv。

- 四项 unittest 测试通过：已知球面距离、排序与静止轨迹、非法输入拒绝、常量训练参考与异常评分。
- demo 完成，生成 100 条训练轨迹及 30 条测试轨迹、模型和分数。
- 独立执行 fit / score 完成，结果文件与 demo 的 scores.csv 逐行一致。
- 当前配置的软件源无法提供 setuptools>=68，editable 安装未成功；已验证使用 PYTHONPATH=src 的无安装运行方式，README 默认使用此方式。

此记录验证程序流程，不验证真实车辆异常检测效果。尚无真实数据、文献对比或创新结论。
