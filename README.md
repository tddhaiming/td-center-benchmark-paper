# 热带低压中心定位 Benchmark 写作工程

当前是分点写作指导，不是需要照抄的正文。黑字明确约定、事实和写作要求；蓝字提供材料索引；图表及18条正式引用已接入。历史资料与当前口径冲突时，以writing_materials/shared/CURRENT_SCOPE.txt、对应章节最新指导及docs/collaboration.md为准。

## 入口

- main.tex：共享工程，sections/：分节指导与写作位置。
- docs/collaboration.md：当前五人分工与交付方式。
- writing_materials/：图表数值、审查证据及引用依据。原始绝对路径仅供负责人追溯，组员无需拥有这些路径。
- writing_materials/references/README.txt：正式引用状态及待最终确认的书目信息。

## 结果口径

30轮36份独立训练的test为主结果；90轮15份仅作val诊断。种子6/7/22，AP不是图片准确率。R3是D同设备18项；R2的5度复用R1。
不重新训练或推理。共享表格和图由负责人维护；不要运行旧scripts/generate_tables.py覆盖现有表格。

## 编译

需要Tectonic或XeLaTeX/latexmk；中文指导字体为Arial Unicode MS，缺少时使用Noto Sans CJK SC。无LaTeX环境可先看包内已编译PDF，编辑tex不需要GPU。字体安装只影响指导稿显示，不影响实验结果。

从工程目录运行：

```sh
python3 scripts/verify_evidence.py
python3 -c "from pathlib import Path; Path('build').mkdir(exist_ok=True)"
tectonic --outdir build main.tex
```

或用latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir=build main.tex。
Overleaf选择XeLaTeX，字体需可用；GitHub不会自动与Overleaf同步。

输出build/main.pdf。基础编译成功不等于写作科学性已验收，仍需负责人审稿。

## 管理

仓库https://github.com/tddhaiming/td-center-benchmark-paper。本次提交提供2026-12-03写作材料快照。各角色先读docs/member_tasks/对应文件；可直接看docs/写作指导_20261203.pdf。无权限可按独立写作包离线交付。
原始数据、权重、完整预测、全文PDF不入写作工程。来源证据留在Benchmark_Managed归档。
