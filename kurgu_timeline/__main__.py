import argparse
import json
from pathlib import Path

from .chapters import mmss, resolve_chapters
from .safety import number

parser = argparse.ArgumentParser(description="Resolve chapter anchors against an edited timeline.")
parser.add_argument("plan", nargs="?", type=Path)
args = parser.parse_args()
try:
    path = args.plan or Path(__file__).resolve().with_name("demo.json")
    plan = json.loads(path.read_text(encoding="utf-8"))
    total = number(plan["total"], "total", lo=0.001)
    intervals = plan.get("intervals", [])
    if not isinstance(intervals, list):
        raise ValueError("intervals must be an array")
    previous_end = 0
    for i, interval in enumerate(intervals):
        src_start = number(interval["src_s"], f"interval {i} source start")
        src_end = number(interval["src_e"], f"interval {i} source end", lo=src_start)
        out_start = number(interval["out_s"], f"interval {i} output start", lo=previous_end, hi=total)
        out_end = number(interval["out_e"], f"interval {i} output end", lo=out_start, hi=total)
        speed = number(interval.get("speed", 1), f"interval {i} speed", lo=0.001)
        if src_end <= src_start or out_end <= out_start:
            raise ValueError(f"interval {i} must have positive duration")
        if abs((src_end - src_start) / speed - (out_end - out_start)) > 0.001:
            raise ValueError(f"interval {i} duration does not match its speed")
        previous_end = out_end
    for chapter in resolve_chapters(plan["chapters"], total, intervals):
        print(f"{mmss(chapter['start'])} {chapter['title']}")
except (AttributeError, KeyError, OverflowError, TypeError, ValueError, OSError) as error:
    parser.exit(2, f"Invalid timeline: {error}\n")
