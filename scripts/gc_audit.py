#!/usr/bin/env python3
"""Read-only GC audit for a one-line-injected Markdown memory file.

Outputs a proposal list only. Never modifies any file.
Usage: python3 gc_audit.py MEMORY.md [--budget-kb 12] [--budget-lines 200]
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

CLOSED_WORDS = ["結案", "已完成", "已取消", "不用再提醒", "不要再提醒",
                "closed", "completed", "cancelled", "canceled", "done"]
DATE_RE = re.compile(r"(20\d{2})-(\d{2})-(\d{2})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("memory_file")
    ap.add_argument("--budget-kb", type=float, default=12)
    ap.add_argument("--budget-lines", type=int, default=200)
    ap.add_argument("--long-line-chars", type=int, default=220)
    args = ap.parse_args()

    path = Path(args.memory_file).expanduser()
    if not path.exists():
        print(f"找不到檔案: {path}")
        return 1
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    size_kb = len(text.encode("utf-8")) / 1024
    today = datetime.date.today()

    print(f"# GC 提案清單（唯讀，未修改任何檔案）")
    print(f"檔案: {path}")
    print(f"大小: {size_kb:.1f} KB / {len(lines)} 行"
          f"（預算 {args.budget_kb} KB / {args.budget_lines} 行）")
    over = size_kb > args.budget_kb or len(lines) > args.budget_lines
    print("狀態: 超出預算，建議壓縮" if over else "狀態: 在預算內")
    print()

    entries = [(i + 1, ln.strip()) for i, ln in enumerate(lines)
               if ln.strip().startswith(("- ", "* "))]

    long_entries = [(n, ln) for n, ln in entries
                    if len(ln) > args.long_line_chars]
    long_entries.sort(key=lambda x: -len(x[1]))
    print(f"## 過長條目（>{args.long_line_chars} 字，建議縮成一句話、明細搬細節層）")
    if long_entries:
        for n, ln in long_entries[:20]:
            print(f"- L{n}（{len(ln)} 字）{ln[:80]}…")
    else:
        print("- 無")
    print()

    deadline_words = ["截止", "到期", "結單", "期限", "前回", "deadline", "expires", "due"]
    print("## 疑似到期（條目含期限字眼且日期已過去，請確認是否仍有效）")
    found = False
    for n, ln in entries:
        if not any(w in ln.lower() for w in deadline_words):
            continue
        dates = [datetime.date(int(y), int(m), int(d))
                 for y, m, d in DATE_RE.findall(ln)
                 if _valid(int(y), int(m), int(d))]
        past = [d for d in dates if d < today]
        future = [d for d in dates if d >= today]
        if past and not future:
            found = True
            print(f"- L{n}（最近日期 {max(past)}）{ln[:80]}…")
    if not found:
        print("- 無")
    print()

    print("## 疑似已結案（建議移出待辦或改標結案）")
    found = False
    for n, ln in entries:
        if any(w in ln.lower() for w in CLOSED_WORDS):
            found = True
            print(f"- L{n} {ln[:80]}…")
    if not found:
        print("- 無")
    print()

    print("## 疑似重複（開頭相同的主題）")
    seen = {}
    dupes = []
    for n, ln in entries:
        key = re.sub(r"[\s\-*]", "", ln)[:12]
        if key in seen:
            dupes.append((seen[key], n, ln))
        else:
            seen[key] = n
    if dupes:
        for first, n, ln in dupes[:20]:
            print(f"- L{first} 與 L{n} 開頭相同: {ln[:60]}…")
    else:
        print("- 無")
    print()
    print("以上皆為提案。刪除、壓縮、搬移請等使用者核准後再執行。")
    return 0


def _valid(y, m, d):
    try:
        datetime.date(y, m, d)
        return True
    except ValueError:
        return False


if __name__ == "__main__":
    sys.exit(main())
