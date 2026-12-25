import json
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parents[1]
rows=[]
for term in range(1,5):
    items=json.loads((root/f"indexes/integrated/current_term_{term}.json").read_text(encoding="utf-8"))
    assert len({x["meeting_id"] for x in items})==len(items)
    assert all(x["term"]==term for x in items)
    rows.extend(items)
assert len({x["meeting_id"] for x in rows})==len(rows)
report={"total":len(rows),"by_term_status":[{"term":t,"status":s,"count":n} for (t,s),n in sorted(Counter((x["term"],x["publication_status"]) for x in rows).items())],"published_by_type":dict(Counter(x["meeting_type"] for x in rows if x["publication_status"]=="published"))}
print(json.dumps(report,ensure_ascii=False,indent=2))
