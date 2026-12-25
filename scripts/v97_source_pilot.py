"""Read-only pilot: verify archived source bytes against the official index."""
import hashlib
import json
from pathlib import Path
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--output", default="v97-pilot.json")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    index = json.loads((root / "indexes/integrated/meetings.json").read_text(encoding="utf-8"))
    rows = []
    for item in index:
        if item.get("publication_status") != "published" or item.get("term") not in (1, 2, 3):
            continue
        path = (root / item["path"]).resolve()
        row = {"meeting_id": item["meeting_id"], "term": item["term"], "path": item["path"]}
        try:
            if not path.is_relative_to(root / "archive"):
                raise ValueError("source outside archive")
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            row.update(sha256=digest, expected_sha256=item["sha256"], bytes=len(raw),
                       lines=len(raw.decode("utf-8").splitlines()),
                       git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                       status="verified" if digest == item["sha256"] else "held")
        except (OSError, ValueError, KeyError) as exc:
            row.update(status="held", error=str(exc))
        rows.append(row)
        if len(rows) >= args.limit:
            break
    Path(args.output).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"selected":len(rows),"verified":sum(r["status"]=="verified" for r in rows)}, ensure_ascii=False))
    if len(rows) != args.limit or any(r["status"] != "verified" for r in rows):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
