"""Look up a topic or schedule the prerequisites of several goals."""
import argparse
from collections import deque
from graphlib import CycleError, TopologicalSorter
import json
import sys
from pathlib import Path


def unique_fields(pairs):
    """Reject ambiguous JSON before converting each object into a dictionary."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"编号或字段 {key!r} 重复。请给新主题换一个编号，或合并重复字段。")
        result[key] = value
    return result


def load_topics():
    source = Path(__file__).with_name("skills.json")
    topics = json.loads(source.read_text("utf-8-sig"), object_pairs_hook=unique_fields)
    if not isinstance(topics, dict) or not topics:
        raise ValueError("最外层应是至少包含一个主题的对象。")
    for key, item in topics.items():
        if not key.strip() or not isinstance(item, dict):
            raise ValueError(f"请填写主题编号，并把 {key!r} 的内容写成对象。")
        title = item.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"{key}.title 需要非空文字。")
        refs = item.get("requires")
        if not isinstance(refs, list) or not all(isinstance(r, str) and r.strip() for r in refs):
            raise ValueError(f"{key}.requires 应为编号列表，没有先修项时填 []。")
        if "check" in item and not isinstance(item["check"], str):
            raise ValueError(f"{key}.check 应为文字。")
    return topics


def exercise(topics, key):
    return topics[key].get("check", "").strip() or f"请在 skills.json 的 {key}.check 中补充练习目标。"


def describe(topics, key):
    if key not in topics:
        return f"未收录 {key}，请运行 python study.py 查看编号。"
    topic = topics[key]
    lines = [topic["title"], "建议先学"]
    for ref in topic["requires"]:
        if ref not in topics:
            raise ValueError(f"skills.json · {key}.requires 未收录 {ref}")
        lines.append(f"  {ref}  {topics[ref]['title']}")
    if not topic["requires"]:
        lines.append("  可以从这里开始")
    lines.append("练习目标")
    lines.append("  " + exercise(topics, key))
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


def format_plan(topics, plan, done=()):
    """Exclude only explicit marks, after validating and ordering the full graph."""
    marked = dict.fromkeys(done)
    for key in marked:
        if key not in topics:
            raise ValueError(f"未收录的已学编号 {key}，请运行 python study.py 查看编号。")

    pending = [key for key in plan if key not in marked]
    if marked:
        lines = [f"本次计划共 {len(plan)} 项，待核对 {len(pending)} 项。"]
        skipped = [key for key in marked if key in plan]
        unrelated = [key for key in marked if key not in plan]
        if skipped:
            lines.append("已学 " + "、".join(skipped) + "。只跳过标记项，不推断前置知识。")
        if unrelated:
            lines.append("不在本次计划中，已忽略 " + "、".join(unrelated) + "。")
        if not pending:
            return "\n".join(lines)
    else:
        lines = [f"建议学习顺序（含目标共 {len(plan)} 项）"]
    lines.append("箭头从目标指向前置知识。")
    for number, key in enumerate(pending, 1):
        reasons = plan[key]
        label = "  [目标]" if key in reasons else ""
        lines.append(f"{number:2}. {key}  {topics[key]['title']}{label}")
        for path in reasons.values():
            if len(path) > 1:
                route = [f"{node}(已学)" if node in marked else node for node in path]
                lines.append("    " + " → ".join(route))
    if pending:
        first = pending[0]
        lines.append(f"先练 {first}　{exercise(topics, first)}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="列出主题、查看直接前置项或安排多个学习目标。")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("key", nargs="?", metavar="编号", help="查询一个主题的直接前置项和练习目标")
    group.add_argument("--plan", nargs="+", metavar="编号", help="查询完整学习顺序，例如 --plan rag tools")
    parser.add_argument("--done", nargs="+", action="extend", default=[], metavar="编号",
                        help="本次计划中跳过的已学项，可指定多个，不保存记录")
    args = parser.parse_args()
    if args.done and not args.plan:
        parser.error("--done 需配合 --plan 使用。")
    try:
        topics = load_topics()
    except (OSError, ValueError) as error:
        parser.error(f"skills.json · {error}")
    if args.plan:
        try:
            plan = build_plan(topics, args.plan)
            text = format_plan(topics, plan, args.done)
        except ValueError as error:
            parser.error(str(error))
        print(text)
    elif args.key is not None:
        try:
            print(describe(topics, args.key))
        except ValueError as error:
            parser.error(str(error))
        return 0 if args.key in topics else 1
    else:
        for key, item in topics.items():
            print(key.ljust(10), item["title"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
