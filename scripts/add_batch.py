"""Merge stories into stories.json.

Usage: python3 scripts/add_batch.py NEW_DOCS.json [stories.json]

NEW_DOCS.json is a JSON list. Each item is either a database doc
({"id": "...", "data": {...}}) or a flat story object with an "id".
Stories already in stories.json (same id) are replaced; new ones are added.
Prints how many stories were added and the total.
"""
import json
import sys

FIELDS = ["id", "date", "n", "cat", "label", "kind", "title", "hook", "body", "why", "src"]


def norm(doc):
    data = dict(doc.get("data", doc))
    data["id"] = doc.get("id") or data.get("id")
    if not data["id"]:
        raise SystemExit("story without id: %r" % (data.get("title"),))
    if "/" in data["id"]:
        data["id"] = data["id"].rsplit("/", 1)[-1]
    if data.get("batch") == "sample":
        data["n"] = data.get("n", 0) + 5
    return {k: data[k] for k in FIELDS if k in data}


def main():
    new_path = sys.argv[1]
    out_path = sys.argv[2] if len(sys.argv) > 2 else "stories.json"
    with open(new_path, encoding="utf-8") as fh:
        new = [norm(d) for d in json.load(fh)]
    try:
        with open(out_path, encoding="utf-8") as fh:
            have = json.load(fh)
    except FileNotFoundError:
        have = []
    by_id = {s["id"]: s for s in have}
    added = sum(1 for s in new if s["id"] not in by_id)
    for s in new:
        by_id[s["id"]] = s
    out = sorted(by_id.values(), key=lambda s: (s.get("date", ""), -s.get("n", 0)), reverse=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("added %d, total %d" % (added, len(out)))


if __name__ == "__main__":
    main()
