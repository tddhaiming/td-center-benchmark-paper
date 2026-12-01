# 热带低压中心定位 Benchmark 论文工程

这是五人共同写作的起始工程，基于用户提供的 Project 1 LaTeX 排版整理。
正文目前是可编译草稿，蓝色 Drafting note 是写作提示，不是定稿内容。

## 先看什么

1. `docs/decisions.md`：已确定范围和待讨论事项。
2. `docs/frozen_main30_methods.md`：既有正式实验方法和图注口径。
3. `docs/collaboration.md`：五人分工草案、分支及合并方式。
4. `main.tex`：主文件；`sections/`：每节正文。

## 结果口径

- 正文：30 轮、已完成的正式测试，R1/R2/R3，共 36 份独立训练权重。
- 附录：90 轮验证集诊断，共 15 份补充训练结果，不替代正式测试排名。
- 三个随机种子为 6、7、22。AP 不是“多少张图预测正确”的准确率。

`evidence/` 保存已验收汇总的少量只读写作快照，`manifest.json` 记录来源和 SHA256。
它不包含数据集、模型权重或完整原始预测；完整实验归档继续保存在负责人机器的 Benchmark_Managed。
`tables/` 从 JSON 自动生成，`figures/` 是已有汇总图。旧图的最终尺寸和取舍可在写作中调整。

## 编译

从仓库根目录运行（Python 3，无额外 Python 依赖）：

```sh
python3 scripts/verify_evidence.py
python3 scripts/generate_tables.py
latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir=build main.tex
```

需要 TeX Live 或 MacTeX 的 XeLaTeX/latexmk 与本工程所用标准宏包。
如果已经有 Tectonic，也可：

```sh
python3 -c "from pathlib import Path; Path('build').mkdir(exist_ok=True)"
tectonic --outdir build main.tex
```

输出 `build/main.pdf`。Overleaf 可上传源码，主文件设为 main.tex，编译器选 XeLaTeX；它与 GitHub 不会因上传自动同步。
当前未配置 GitHub Actions 或协作者权限。

## GitHub 协作

计划仓库：`tddhaiming/td-center-benchmark-paper`，默认 private。
先 clone，再新建 `writing/章节名` 分支提交，提 PR 由负责人合并。
不要把整个实验目录复制进来。不要提交密码、学号表、数据集、模型或编译缓存。

参见 `docs/template_origin.md` 了解模板沿用范围。
