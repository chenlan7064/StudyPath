"""Look up a topic or schedule the prerequisites of several goals."""
import argparse
from collections import deque
from graphlib import CycleError, TopologicalSorter
import json
import sys
from pathlib import Path


def describe(topics, key):
    if key not in topics:
        return f"未收录 {key}，请运行 python study.py 查看编号。"
    topic = topics[key]
    lines = [topic["title"], "建议先学"]
    for ref in topic["requires"]:
        lines.append(f"  {ref}  {topics[ref]['title']}")
    if not topic["requires"]:
        lines.append("  可以从这里开始")
    lines.append("练习目标")
    lines.append("  " + topic["check"])
    return "\n".join(lines)


def build_plan(topics, targets):
    """Map each topic in study order to one shortest explanation per target."""
    reasons = {}
    for target in dict.fromkeys(targets):
        if target not in topics:
            raise ValueError(f"未收录 {target}，请运行 python study.py 查看编号。")
        # A topic is visited once per target, so a shared topic keeps both reasons.
        pending = deque([target])
        paths = {target: [target]}
        while pending:
            key = pending.popleft()
            reasons.setdefault(key, {})[target] = paths[key]
            for ref in topics[key]["requires"]:
                if ref not in topics:
                    raise ValueError(f"{key} 引用了未收录的前置项 {ref}。")
                if ref not in paths:
                    paths[ref] = paths[key] + [ref]
                    pending.append(ref)
    if not reasons:
        raise ValueError("请至少选一个学习目标。")

    # The graph stores prerequisites, exactly the predecessors expected by graphlib.
    prerequisites = {key: topics[key]["requires"] for key in reasons}
    try:
        order = TopologicalSorter(prerequisites).static_order()
        return {key: reasons[key] for key in order}
    except CycleError as error:
        # graphlib reports edges from prerequisite to dependent. Show catalog direction.
        loop = " → ".join(reversed(error.args[1]))
        raise ValueError(f"前置项形成循环，无法安排顺序。{loop}") from error


def format_plan(topics, plan):
    lines = [f"建议学习顺序（含目标共 {len(plan)} 项）", "箭头从目标指向前置知识。"]
    for number, (key, reasons) in enumerate(plan.items(), 1):
        label = "  [目标]" if key in reasons else ""
        lines.append(f"{number:2}. {key}  {topics[key]['title']}{label}")
        for path in reasons.values():
            if len(path) > 1:
                lines.append("    " + " → ".join(path))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="列出主题、查看直接前置项或安排多个学习目标。")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("key", nargs="?", metavar="编号", help="查询一个主题的直接前置项和练习目标")
    group.add_argument("--plan", nargs="+", metavar="编号", help="查询完整学习顺序，例如 --plan rag tools")
    args = parser.parse_args()
    topics = json.loads(Path(__file__).with_name("skills.json").read_text("utf8"))
    if args.plan:
        try:
            plan = build_plan(topics, args.plan)
        except ValueError as error:
            parser.error(str(error))
        print(format_plan(topics, plan))
    elif args.key is not None:
        print(describe(topics, args.key))
        return 0 if args.key in topics else 1
    else:
        for key, item in topics.items():
            print(key.ljust(10), item["title"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
