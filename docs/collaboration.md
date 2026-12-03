# 五人写作协作安排（2026-12-03）

当前安排优先于历史任务卡和旧分工建议。

| 人员 | 主笔 | 额外核对 |
|---|---|---|
| 负责人 | 引言、R2框宽、摘要、结论、讨论整合 | 流程图、全稿与公共配置表 |
| A | 四模型比较：sections/04_model_comparison.tex | Faster R-CNN配置 |
| B | 90轮诊断：sections/09_supplement90.tex | RT-DETR配置及训练解释 |
| C | 数据方法与案例：sections/03_methods.tex、sections/10_diagnostics.tex | 热图方法、标签与评价审查 |
| D | R3：sections/06_data_initialisation.tex | 数据量/初始化及两套YOLO差异 |

每人另交2至3条讨论要点及证据，不分别修改整节Discussion。
负责人维护main.tex、preamble.tex、references.bib、tables、figures和数值源。新增引用写入个人added_references.bib供合并，勿直接冲突修改公共文献库。
不要运行旧scripts/generate_tables.py覆盖正式表格。当前表格已随包提供。

## 写作顺序与交付

先读指导稿、自己任务及证据。建议先交段落提纲：每段回答什么、用什么图表/引用、允许下什么结论。提纲检查是尽早纠偏，不要求等待一个额外的训练gate或approval；无疑点可继续写作。
正文草拟为英文，写作说明、提纲和问题可中文；若负责人另定语言再统一调整。
原黑字为写作指导，不要直接保留为正式正文。蓝色索引继续保留供审稿；不可改实验数字和口径。图表/图注保留，修改图注含义须提出问题。
普通语言和结构自行组织；发现数值、方法或证据冲突，记录具体位置，暂停该项结论并询问负责人，其余可继续。

## GitHub与离线回传

有仓库权限：从负责人确认的当前快照建writing/A、writing/B、writing/C或writing/D分支，只提交本人章节和交付说明，通过PR由负责人合并。
仓库https://github.com/tddhaiming/td-center-benchmark-paper；本次提交为2026-12-03写作材料基线。角色入口见docs/member_tasks/A.txt至D.txt，预览见docs/写作指导_20261203.pdf。未获权限可离线按包内pack_return.py生成回传ZIP，不必等待权限。
不要求上传模型、数据或全文PDF。无需训练、重新推理或GPU。
当前尚未核实协作者权限及服务器保护，不把这些协作规则描述成已强制执行。

## 开始编辑前

确认自己的工作已保存，再从远端main建立角色分支。不要在已有未提交修改时盲目切换或重置。新克隆可执行：

```sh
git clone https://github.com/tddhaiming/td-center-benchmark-paper.git
cd td-center-benchmark-paper
git switch -c writing/A
```

将A替换为本人角色；已有同名分支就继续使用，不重复创建。提交本人章节与docs/member_returns/角色/说明，然后push角色分支，在GitHub创建指向main的PR。
仓库所有者需邀请协作者才可访问私有仓库；不能仅凭有链接断言已拥有权限。
