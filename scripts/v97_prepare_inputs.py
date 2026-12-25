"""Prepare v96 source inputs without changing the archived records."""
import argparse
import hashlib
import json
import re
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", required=True, type=Path)
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--offset", type=int, default=0)
    a = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    index = json.loads((root / "indexes/integrated/meetings.json").read_text(encoding="utf-8"))
    items = [x for x in index if x.get("publication_status") == "published" and x.get("term") in (1,2,3)]
    items.sort(key=lambda x: (x["term"], x["date"], x["meeting_id"]))
    a.work_dir.mkdir(parents=True, exist_ok=True)
    (a.work_dir / "raw").mkdir(exist_ok=True)
    batch = []
    for x in items[a.offset:a.offset+a.limit]:
        path = (root / x["path"]).resolve()
        if not path.is_relative_to(root / "archive"):
            raise ValueError("source outside archive")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != x["sha256"]:
            raise ValueError("source hash mismatch: " + x["meeting_id"])
        sid = str(x["source_id"])
        if not sid.isdecimal():
            raise ValueError("invalid source ID")
        title = x["title"]
        short = re.sub(r"^.*?제\d+회\[.*?\]\([^)]*\)\s*", "", title)
        committee = re.split(r"\s+제\d+차", short)[0]
        row = dict(x, id=sid, committee=committee, short_title=short)
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest()
        (a.work_dir / "raw" / (sid + ".json")).write_text(json.dumps({"content":raw.decode("utf-8"),"sha":blob,"path":x["path"]}, ensure_ascii=False), encoding="utf-8")
        batch.append(row)
    for name, data in [("batch",batch),("legacybatch",[])]:
        (a.work_dir / (name+".json")).write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({"eligible":len(items),"prepared":len(batch),"offset":a.offset}))
if __name__ == "__main__":
    main()
