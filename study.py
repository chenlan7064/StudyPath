"""Look up one topic in the study plan with Python's standard library."""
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


if __name__ == "__main__":
    topics = json.loads(Path(__file__).with_name("skills.json").read_text("utf8"))
    if len(sys.argv) == 1:
        for key, item in topics.items():
            print(key.ljust(10), item["title"])
    elif len(sys.argv) == 2:
        print(describe(topics, sys.argv[1]))
        sys.exit(0 if sys.argv[1] in topics else 1)
    else:
        sys.exit("用法：python study.py [编号]")
