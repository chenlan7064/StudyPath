# StudyPath

一个本地学习主题查询工具。输入想学的技术，查看前置知识和练习目标。一次选多个目标时，共用的基础只排一次。

在本目录打开终端，使用 Python 3.12 或 3.13。仅用标准库。

```sh
python study.py
python study.py dense
python study.py --plan rag tools
python -m unittest -v
```

第一条列出所有编号。第二条保留初版的单层查询。比如向量检索 `dense` 的直接前置是关键词检索 `sparse`。第三条把检索增强问答和模型工具调用安排到一起。第四条运行测试。

## 两个目标共用一门基础

`rag` 有 7 项前置，`tools` 有 4 项。Python、自动化测试、HTTP 和评测两边都用得到。合并后连同两个目标共 9 项。下面是输出的开头。

```text
建议学习顺序（含目标共 9 项）
箭头从目标指向前置知识。
 1. python  Python 基础
    rag → http → test → python
    tools → metrics → python
```

编号顺序是建议学习顺序。箭头从目标向前追溯，说明这项基础用在了哪里。计划末尾会显示第一项练习。这里可以直接拿目录文件练习，试着区分 `python` 的空先修列表和 `typo` 这个未知编号。读 [skills.json](skills.json) 能找到每个主题的标题、直接前置编号和练习目标。

## 调整本次计划

如果已经学过 Python 和 HTTP，可以临时标记这两项。

```sh
python study.py --plan rag tools --done python http
```

原计划的 9 项还剩 7 项待核对。第一项是自动化测试，理由中会出现 `rag → http(已学) → test` 和 `tools → http(已学) → test`。学过 HTTP 不能说明已经练过测试。末尾的练习也随第一项变成了自动化测试。

程序先检查所有依赖并排好顺序，再隐藏标记项。即使标记了目标本身，它的其他前置项仍会列出。也可以标记全部相关主题，此时显示待核对 0 项。重复标记只算一次，目录中存在但与计划无关的编号会提示忽略，拼错编号会停止。标记仅本次有效，重新执行时省略 `--done` 即可查看完整计划。

## 在课表里加一门练习

先在副本里运行 `python study.py --plan tx --done python test http`。事务与并发（`tx`）还需要 SQL，所以程序建议先练 `sql`。

在 `skills.json` 最外层的右花括号前加一个逗号，再插入下面这条记录。保留原来的 `tx`。每门课都要有标题 `title` 和先修编号列表 `requires`，无先修时填 `[]`。

```text
"retry": {
  "title": "表单重发",
  "requires": ["tx", "ops"],
  "check": "重发同一次提交只写一条，重新打开表单还能另存。"
}
```

保存为 UTF-8（可带 BOM）。运行 `python study.py --plan retry --done python sql test http`，先练事务和服务排错，最后练表单重发。

如果复制旧记录时忘了把编号 `tx` 改成 `retry`，后面的同名记录可能覆盖原来的先修项。程序在读取整份文件时检查重复编号和同一条记录里的重复字段，遇到重复会指出键名，返回 2。改正后重新运行第一条命令，确认 SQL 仍在计划中。漏填练习说明时，直接查询或轮到该主题时会提示补充 `check`。

## 查路径和排顺序

试一下 `python study.py --plan gnn`。图上消息传递 `gnn` 依赖 Python 和评测，评测本身也依赖 Python。直接倒转广度优先搜索取出的 `gnn, python, metrics`，会让评测跑到 Python 前面。

[build_plan](study.py) 为每个目标分别做广度优先搜索，保留从目标到每个前置项的一条最短路径。随后把这些主题和依赖交给 `graphlib.TopologicalSorter` 排序，让每项都排在自己的前置项之后。这个例子得到 `python, metrics, gnn`。没有依赖关系的主题可以有多种合法顺序。

[测试](test_plan.py)包括重复目标、目标本身也是前置项、缺少编号和循环。选中范围内出现循环或缺失引用时，整次规划停止。未被选中的独立分支不参与计算。

如果改过 `skills.json`，可以运行 `python study.py gnn` 检查直接先修项。查询的编号不存在时，程序退出并返回 1。若该主题存在，但它引用了拼错的编号，程序会指出课程、字段和缺失的编号，返回 2，不输出残缺的列表。

目录记录建议顺序，是否已学由使用者自行指定。程序不评定熟练程度。每个目标保存完整路径，适合小型目录。
