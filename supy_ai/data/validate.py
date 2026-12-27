"""Strict local JSONL dataset validator."""
import argparse,json
from pathlib import Path
ROLES={"system","user","assistant"}
def validate_record(row):
 e=[]
 if not isinstance(row,dict): return ["record_not_object"]
 req={"messages","source","license"}
 if not req.issubset(row): e.append("missing_required_fields")
 if set(row)-req-{"language","split"}: e.append("unknown_fields")
 for k in ("source","license"):
  if k in row and (not isinstance(row[k],str) or not row[k].strip()): e.append("invalid_"+k)
 if "split" in row and (not isinstance(row["split"], str) or row["split"] not in {"train","validation","test"}): e.append("invalid_split")
 ms=row.get("messages")
 if not isinstance(ms,list) or len(ms)<2: e.append("messages_must_contain_at_least_two_items")
 else:
  for i,m in enumerate(ms):
   if not isinstance(m,dict) or set(m)!={"role","content"}: e.append(f"invalid_message_shape_{i}"); continue
   if not isinstance(m["role"], str) or m["role"] not in ROLES: e.append(f"invalid_role_{i}")
   if not isinstance(m["content"],str) or not m["content"].strip(): e.append(f"empty_or_invalid_content_{i}")
   elif len(m["content"])>100000: e.append(f"content_too_long_{i}")
  if not any(isinstance(m,dict) and m.get("role")=="user" for m in ms): e.append("missing_user_message")
  if not any(isinstance(m,dict) and m.get("role")=="assistant" for m in ms): e.append("missing_assistant_message")
 return e
def validate_file(path):
 failures=[]; count=0
 with Path(path).open(encoding="utf-8") as stream:
  for n,line in enumerate(stream,1):
   if not line.strip(): failures.append({"line":n,"errors":["blank_line"]}); continue
   count+=1
   try: row=json.loads(line)
   except json.JSONDecodeError: failures.append({"line":n,"errors":["invalid_json"]}); continue
   errors=validate_record(row)
   if errors: failures.append({"line":n,"errors":errors})
 return count,failures
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",required=True); a=p.parse_args()
 try: count,failures=validate_file(a.input)
 except OSError as ex: p.error(str(ex))
 print(json.dumps({"records":count,"invalid_records":len(failures),"failures":failures},ensure_ascii=False,indent=2))
 return int(bool(failures))
if __name__=="__main__": raise SystemExit(main())
