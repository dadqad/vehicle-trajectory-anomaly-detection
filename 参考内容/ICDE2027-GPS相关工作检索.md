# ICDE 2027 列表中的轨迹相关工作与 GitHub 检索

核查日期：2026-12-12。来源：[用户指定接收列表](https://icde2027.github.io/accepted-papers.html)。页面显示编号 01–127；已检查全页标题和相关作者信息，并对候选进行网页/GitHub 仓库搜索。本记录不是全文综述，也不是代码复现报告。

页面年份存在不一致：页眉、页脚写 ICDE 2027，但正文小标题写“Accepted Research Papers for ICDE 2026”。本记录按用户给定 URL 及页眉归档，同时保留该异常；正式引用需核对最终出版元数据。

## 直接涉及地理移动轨迹的候选

| 列表编号 | 工作 | GitHub 与核验状态 | 论文入口 |
| --- | --- | --- | --- |
| 45 | D2TAD: Robust Trajectory Anomaly Detection on Incomplete Data via Discrete Diffusion Modeling | [ZJU-DAILY/D2TAD](https://github.com/ZJU-DAILY/D2TAD)，README 对应完整题名；已在本项目收录 | 暂未取得正文 |
| 60 | TrajDC: Efficient Trajectory Similarity Learning with Length-Adaptive Dataset Condensation | [Justin0107Justin/TrajDC](https://github.com/Justin0107Justin/TrajDC)，候选实现；README 有 Porto/Geolife/T-Drive、相似度和凝缩实验，但未明确论文题名/作者引用，暂不称已确认官方代码 | [共同作者主页](https://liweideng0830.github.io/)列有题名，未见该条目独立全文链接 |
| 79 | Tracing the Unseen: Trajectory Recovery from Cellular Records | 精确题名、关键词及 GitHub 仓库搜索暂未匹配；不能推断其未开源 | 当前只确认接收列表记录 |
| 118 | Risk-aware Road-network Trajectory Synthesis under Local Differential Privacy（方法名 TrajRACE） | [xianghz123/TrajRACE-main](https://github.com/xianghz123/TrajRACE-main)，README 明确匹配论文题名并提供实验流程；作者身份及与论文版本的对应仍可进一步核对 | [arXiv 2610.16384](https://arxiv.org/abs/2610.16384)，题名和作者匹配 |

蜂窝记录恢复是相邻移动轨迹观测问题，不等同于原始 GPS 输入。以上四篇中，目前直接面向异常轨迹检测的是 D2TAD；不能仅凭题名将其他三篇称为异常检测基线。

## POI 与交通预测等相邻方向

| 编号 | 工作 | GitHub 核验 | 对本项目的关联判断 |
| --- | --- | --- | --- |
| 68 | Category-Anchored Large Language Models for Next POI Recommendation（ANCHOR） | [iLearn-Lab/ICDE2027-ANCHOR](https://github.com/iLearn-Lab/ICDE2027-ANCHOR)，仓库明确自述为该论文实现，含 paper.pdf；[arXiv 入口](https://arxiv.org/abs/2610.39518)尚待另行核对正文 | 使用签到序列预测 POI，可参考语义与候选约束；不是车辆异常检测 |
| 32 | CRSTNet：自适应聚类路由的时空预测 | [DMALab-Code/CRSTNet](https://github.com/DMALab-Code/CRSTNet)，README 明确题名匹配 | 可关注计算效率，不当作轨迹异常基线 |
| 51 | 异常条件下解耦时空专家的鲁棒交通流预测 | 搜到 [YjeLab/sthen](https://github.com/YjeLab/sthen)，但 README 只有另一标题 STHEN，无原论文题名/作者绑定，属于未确认候选 | 交通流预测，不等同于车辆轨迹异常检测 |
| 02 | 跨城少样本交通预测、拓扑无关交互专家 | 网页与 GitHub 关键词搜索暂未匹配确切实现 | 交通预测相邻方向 |
| 13 | 跨城交通预测的双高效联邦时空迁移 | 网页未找到确切实现；GitHub API 后续查询触发限流，检索未完成 | 交通预测相邻方向 |
| 97 | M²Net：时空预测的尺度结构与原型分解 | 本轮仅按接收列表登记，未核验对应代码 | 低优先级方法线索 |

另有城市区域表征（96、99）、多模态时空预测（40）、地理实体对齐（37）、OpenStreetMap 查询（100）等地理/时空主题；不能仅凭主题认定使用车辆 GPS，暂不列为直接轨迹工作。

## 容易误收录的项目

[TrajRetrievecode/TrajRetrieve](https://github.com/TrajRetrievecode/TrajRetrieve)，列表编号 76，README 明确处理 AppWorld、ALFWorld、SWE-Bench Pro 中智能体执行片段的检索。这里的 trajectory 是执行记录，不是 GPS 移动轨迹，因此从本项目的直接参考候选中排除。

## 检索边界与研究用途

- GitHub API 使用仓库名/描述关键词检索，不能替代全站代码搜索；无命中不代表不存在。TrajDC 的另一个相似名字 TrajDCM 未因名称相似而收录。
- 新链接只完成在线核验与登记，本轮未克隆、安装或运行新仓库，也未下载新增论文。
- 对方向 A，优先级建议：D2TAD 的直接相关性最高；蜂窝恢复可作为观测不完整问题的线索；TrajDC 可关注数据与效率；TrajRACE 可关注路网约束及数据生成。以上为选题判断，尚非方法有效性结论。
- 用户要求先阅读 D2TAD 仍受全文未取得限制；本轮新检索不改变该事实，也不能据其他工作反推 D2TAD 的局限。
