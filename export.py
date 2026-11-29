import json,glob,sys
out=[]
for f in glob.glob(sys.argv[1]+"/*.json"):
    d=json.load(open(f)); data=d.get("data",d); data["id"]=d.get("id") or f.split("/")[-1][:-5]
    if data.get("batch")=="sample": data["n"]=data.get("n",0)+5
    out.append({k:data[k] for k in ["id","date","n","cat","label","kind","title","hook","body","why","src"] if k in data})
out.sort(key=lambda s:(s["date"],-s.get("n",0)),reverse=True)
json.dump(out,open(sys.argv[2],"w"),ensure_ascii=False,indent=1)
print(len(out))
