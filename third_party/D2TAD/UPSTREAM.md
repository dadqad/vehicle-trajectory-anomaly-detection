# D2TAD 作者源码快照

- 来源：https://github.com/ZJU-DAILY/D2TAD
- 上游提交：a87d65c3baed96a4fabc22a0f02f1d8f3d683bf5
- 收录日期：2026-12-12
- 作者工作：D2TAD: Robust Trajectory Anomaly Detection on Incomplete Data via Discrete Diffusion Modeling

本目录保存上游受 Git 跟踪的文件，排除框架图 PDF，源码及配置未经修改。保留作者 README 与框架 PNG。原始仓库未包含 LICENSE 文件；本项目未替上游代码授予新的许可证。

当前已完成文件逐一 SHA256 对照与 Python 语法检查；尚未在 Linux GPU 上完成训练/评分，不能据此声称复现论文指标。后续修改必须记录相对上游的差异。

Python 3.10、PyTorch 2.0.1 + CUDA 11.8 为拟用环境。原始数据放本目录的 data/ 下，运行产物放 outputs/ 下，均不提交 Git。作者默认 valid_file 指向 test_data_init.npy，正式新实验需另行定义独立验证集。
