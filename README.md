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

编号顺序是建议学习顺序。箭头从目标向前追溯，说明这项基础用在了哪里。用 `python study.py python` 可以查看第一项的练习。读 [skills.json](skills.json) 能找到每个主题的标题、直接前置编号和练习目标。

## 查路径和排顺序

试一下 `python study.py --plan gnn`。图上消息传递 `gnn` 依赖 Python 和评测，评测本身也依赖 Python。直接倒转广度优先搜索取出的 `gnn, python, metrics`，会让评测跑到 Python 前面。

[build_plan](study.py) 为每个目标分别做广度优先搜索，保留从目标到每个前置项的一条最短路径。随后把这些主题和依赖交给 `graphlib.TopologicalSorter` 排序，让每项都排在自己的前置项之后。这个例子得到 `python, metrics, gnn`。没有依赖关系的主题可以有多种合法顺序。

[测试](test_plan.py)包括重复目标、目标本身也是前置项、缺少编号和循环。选中范围内出现循环或缺失引用时，整次规划停止。未被选中的独立分支不参与计算。

这份小目录记录建议学习顺序，尚未接入个人学习进度。结果包含已经会的内容。每个目标保存完整路径，适合小型目录。
