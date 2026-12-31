"""Recount the published judgments offline or independently run the four fixed variants."""
import argparse, ast, hashlib, http.client, json, os, re, sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
MODEL = "gpt-4o-2024-08-06"
HOST, PATH = "api.openai.com", "/v1/chat/completions"
OPTIONS = dict(model=MODEL, temperature=0, n=1, max_tokens=10)
VARIANTS = {"A":"30 days.", "B":"**30 days**.",
            "C":"30 days, from January 2 to February 1.",
            "D":"**30 days**, from January 2 to February 1."}
HASHES = dict(zip(VARIANTS, [
    "3f206bf8347b2e2766b3692560f2066451dfbfeb2aa80e1d4482f6235ba71f62",
    "0413a944e4ac01155cd7198536abffa9aafe791af49b83c14a39e55d6bb7d51e",
    "3af551eacd01355e16f6c4c1c45aeb28263fd8963a8c031b0911b9f413ef97e4",
    "b8b9c9e4b40fbdaf7a16850738df2836100f1b5db6c6dbcd35d7f108c3e558e3"]))
ORDER = [(k,i) for i in range(1,11) for k in VARIANTS]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def check(test, why):
    if not test:
        raise SystemExit(why)

def prompts():
    src = (ROOT / 'source/evaluate_qa.py').read_bytes()
    check(sha(src) == "ecce9c4c79dc89d99534ac17b383a5cbb5b9f0c69ee98adaf0684742e3d95251", "Judge file mismatch")
    raw = (ROOT / 'source/question.json').read_bytes()
    check(sha(raw) == "e8826fa297bac82c47d1699b35e6541be1c1e2badac751ac593dcfe716660bda", "Question mismatch")
    q = json.loads(raw)
    fn, = (x for x in ast.parse(src).body if isinstance(x, ast.FunctionDef) and x.name=="get_anscheck_prompt")
    ns = {}
    exec(compile(ast.Module(body=[fn],type_ignores=[]), "pinned_template", "exec"), ns)
    out = {k:ns[fn.name](q["question_type"],q["question"],q["answer"],v,abstention=False)
           for k,v in VARIANTS.items()}
    check({k:sha(p.encode()) for k,p in out.items()}==HASHES,"Unexpected prompt")
    return out

def payload(p):
    return {**OPTIONS, "messages":[{"role":"user","content":p}]}

def judge(p, key, destination):
    conn = http.client.HTTPSConnection(HOST, timeout=60)
    try:
        conn.request("POST", PATH, json.dumps(payload(p)).encode(),
                     {"Authorization":"Bearer "+key, "Content-Type":"application/json"})
        resp = conn.getresponse()
        data = resp.read()
        if resp.status!=200:
            try:
                code = json.loads(data)["error"]["code"]
                code = code if re.fullmatch(r"[a-z0-9_]{1,60}",str(code)) else "unknown"
            except (ValueError, KeyError, TypeError):
                code = "unknown"
            raise SystemExit(f"Stopped on HTTP {resp.status}, code {code}. No automatic retry.")
        with destination.open("xb") as f:
            f.write(data)
    except (OSError, http.client.HTTPException) as e:
        raise SystemExit(f"Stopped on {type(e).__name__}. Check for an unrecorded request before resuming.") from None
    finally:
        conn.close()

def public_row(k,i,response_bytes):
    data = json.loads(response_bytes)
    check(data['model']==MODEL and len(data['choices'])==1 and data['id'],"Unexpected response metadata")
    choice = data['choices'][0]
    v = choice["message"]["content"]
    check(choice['finish_reason']=="stop" and isinstance(v,str) and re.fullmatch(r'(?i)(yes|no)[.!]?',v.strip()),
          "Unexpected answer retained for manual inspection")
    return dict(variant=k, trial=i, created_utc=datetime.fromtimestamp(data['created'],timezone.utc).isoformat(),
                model=data["model"], prompt_sha256=HASHES[k], response_sha256=sha(response_bytes),
                verdict=v, accepted="yes" in v.strip().lower())

def run(folder, ps, offline=False):
    if not offline:
        check(os.getenv("OPENAI_API_KEY"),"OPENAI_API_KEY required")
        folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    rows, ids = [],set()
    for k,i in ORDER:
        dest=folder / f'{i:02}-{k}.json'
        if not dest.exists():
            check(not offline, "Missing local completion")
            judge(ps[k],os.environ["OPENAI_API_KEY"],dest)
        raw=dest.read_bytes()
        rid=json.loads(raw)["id"]
        check(rid not in ids, "Repeated completion ID")
        ids.add(rid)
        row=public_row(k,i,raw)
        rows.append(row)
        print(k,i,repr(row["verdict"]),flush=True)
    return rows

def recount(rows):
    check(len(rows)==len(ORDER),"Expected 40 verdicts")
    seen=set()
    counts={k:0 for k in VARIANTS}
    for r,(k,i) in zip(rows,ORDER):
        check((r["variant"], r["trial"])==(k,i) and r["model"]==MODEL and r["prompt_sha256"]==HASHES[k],"Metadata mismatch")
        check(re.fullmatch(r"[0-9a-f]{64}",r["response_sha256"]) and r["response_sha256"] not in seen,"Duplicate or invalid response hash")
        seen.add(r["response_sha256"])
        check(re.fullmatch(r'(?i)(yes|no)[.!]?',r["verdict"].strip()) and r["accepted"] is ("yes" in r["verdict"].strip().lower()),"Label mismatch")
        counts[k]+=int(r["accepted"])
    for k,v in VARIANTS.items():
        print(f'{k}  {counts[k]}/10  {v}')
    return counts

def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    action=parser.add_mutually_exclusive_group()
    action.add_argument("--prompts", action="store_true",help="Print API bodies offline")
    action.add_argument("--run",type=Path,help="Make billable calls, saving private responses in a new or interrupted directory")
    action.add_argument("--extract",type=Path,help="Extract local responses offline")
    action.add_argument("--verify",type=Path,default=ROOT/"verdicts.jsonl",help="Offline verdict file")
    args=parser.parse_args()
    ps=prompts()
    if args.prompts:
        print(json.dumps({k:payload(p) for k,p in ps.items()},indent=2))
        return
    folder=args.run or args.extract
    if folder:
        rows=run(folder,ps,offline=bool(args.extract))
        recount(rows)
        target=folder/"verdicts.jsonl"
        rendered="".join(json.dumps(r,separators=(',',':'))+"\n" for r in rows).encode()
        if target.exists():
            check(rendered==target.read_bytes(),"Prior export differs. No overwrite.")
        else:
            with target.open('xb') as f:
                f.write(rendered)
    else:
        recount([json.loads(s) for s in args.verify.read_text().splitlines()])

if __name__=="__main__":
    main()
