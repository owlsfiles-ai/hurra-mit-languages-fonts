#!/usr/bin/env python3
"""Create MIT edition from original procedural fonts owned by owlsfiles-ai.
Dual-licensing by rights holder: glyphs unchanged, family renamed HurraMIT *, license metadata BSD."""
import pathlib, re, json, hashlib
from fontTools.ttLib import TTFont
SRC=pathlib.Path.home()/"workspace/gpl-fonts"
OUT=pathlib.Path.home()/"workspace/mit-fonts"
CATS={"styles":"hurra-mit-styles-fonts","languages":"hurra-mit-languages-fonts","kfgqpc-alternatives":"hurra-mit-alternatives-fonts"}
LIC="MIT License. Permission is granted to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies, subject to including the copyright and permission notice. See LICENSE."
for cat,repo in CATS.items():
    dest=OUT/repo; (dest/"fonts/ttf").mkdir(parents=True,exist_ok=True); (dest/"fonts/woff2").mkdir(parents=True,exist_ok=True)
    manifest=[]
    for src in sorted((SRC/cat).rglob("*.ttf")):
        f=TTFont(src)
        name=f["name"]
        def get(i):
            r=name.getDebugName(i); return r or ""
        fam=get(16) or get(1); sub=get(17) or get(2) or "Regular"; full=get(4) or f"{fam} {sub}"; ps=get(6) or src.stem
        newfam="HurraMIT "+fam; newfull="HurraMIT "+full; newps="HurraMIT-"+re.sub(r'[^A-Za-z0-9-]','',ps)
        for nid,val in [(1,newfam),(3,f"1.0;OWLS;{newps}"),(4,newfull),(6,newps),(16,newfam),(17,sub),
                        (0,"Copyright (c) 2026, Hamza (owlsfiles-ai). Original procedural glyphs."),
                        (13,LIC),(14,"https://spdx.org/licenses/MIT.html")]:
            name.setName(val,nid,3,1,0x409); name.setName(val,nid,1,0,0)
        if "OS/2" in f: f["OS/2"].fsType=0
        outname="HurraMIT-"+src.name
        ttf=dest/"fonts/ttf"/outname; f.flavor=None; f.save(ttf)
        f.flavor="woff2"; f.save(dest/"fonts/woff2"/(outname[:-4]+".woff2")); f.close()
        manifest.append({"file":outname,"family":newfam,"style":sub,"source_category":cat,
                         "sha256":hashlib.sha256(ttf.read_bytes()).hexdigest()})
    (dest/"fonts/manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=1))
    print(repo,len(manifest))
