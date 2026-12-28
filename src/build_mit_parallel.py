#!/usr/bin/env python3
import pathlib,re,json,hashlib
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
SRC=pathlib.Path.home()/"workspace/gpl-fonts"; OUT=pathlib.Path.home()/"workspace/mit-fonts"
CATS={"styles":"hurra-mit-styles-fonts","languages":"hurra-mit-languages-fonts","kfgqpc-alternatives":"hurra-mit-alternatives-fonts"}
LIC="MIT License. Permission is granted to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies, subject to including the copyright and permission notice. See LICENSE."
def job(arg):
 cat,srcs=arg; src=pathlib.Path(srcs); dest=OUT/CATS[cat]
 outname="HurraMIT-"+src.name; ttf=dest/"fonts/ttf"/outname; woff=dest/"fonts/woff2"/(outname[:-4]+".woff2")
 if ttf.exists() and woff.exists() and ttf.stat().st_size>1000 and woff.stat().st_size>1000:
  try:
   f=TTFont(ttf); fam=f["name"].getDebugName(16) or f["name"].getDebugName(1); sub=f["name"].getDebugName(17) or "Regular"; f.close()
   if fam.startswith("HurraMIT"): return cat,{"file":outname,"family":fam,"style":sub,"source_category":cat,"sha256":hashlib.sha256(ttf.read_bytes()).hexdigest()}
  except Exception: pass
 f=TTFont(src); name=f["name"]
 fam=name.getDebugName(16) or name.getDebugName(1) or src.stem; sub=name.getDebugName(17) or name.getDebugName(2) or "Regular"
 full=name.getDebugName(4) or f"{fam} {sub}"; ps=name.getDebugName(6) or src.stem
 newfam="HurraMIT "+fam; newfull="HurraMIT "+full; newps="HurraMIT-"+re.sub(r'[^A-Za-z0-9-]','',ps)
 for nid,val in [(1,newfam),(3,f"1.0;OWLS;{newps}"),(4,newfull),(6,newps),(16,newfam),(17,sub),(0,"Copyright (c) 2026, Hamza (owlsfiles-ai). Original procedural glyphs."),(13,LIC),(14,"https://spdx.org/licenses/MIT.html")]:
  name.setName(val,nid,3,1,0x409); name.setName(val,nid,1,0,0)
 if "OS/2" in f: f["OS/2"].fsType=0
 ttf.parent.mkdir(parents=True,exist_ok=True); woff.parent.mkdir(parents=True,exist_ok=True)
 f.flavor=None; f.save(ttf); f.flavor="woff2"; f.save(woff); f.close()
 return cat,{"file":outname,"family":newfam,"style":sub,"source_category":cat,"sha256":hashlib.sha256(ttf.read_bytes()).hexdigest()}
jobs=[]
for cat in CATS:
 for src in sorted((SRC/cat).rglob("*.ttf")): jobs.append((cat,str(src)))
print("jobs",len(jobs),flush=True)
res={c:[] for c in CATS}
with ProcessPoolExecutor(max_workers=4) as ex:
 for i,(cat,m) in enumerate(ex.map(job,jobs,chunksize=4),1):
  res[cat].append(m)
  if i%50==0: print(i,flush=True)
for cat,repo in CATS.items():
 ms=sorted(res[cat],key=lambda x:x["file"])
 (OUT/repo/"fonts/manifest.json").write_text(json.dumps(ms,ensure_ascii=False,indent=1))
 print(repo,len(ms))
