import ast, sys
D="/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/pillar2_v2_itf_20261202/"
mods={"p1_itf":"p1_itf_features","p2":"p2_build_panel_v2","p4":"p4_scorecards_v2","p6":"p6_export_shadow_v2"}
alias_in={}  # per module: alias -> modkey
defs={}
for k,m in mods.items():
    t=ast.parse(open(D+m+".py").read())
    d={}
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): d[n.name]=n
        elif isinstance(n,(ast.Assign,ast.AnnAssign)):
            tg=n.targets if isinstance(n,ast.Assign) else [n.target]
            for x in tg:
                if isinstance(x,ast.Name): d[x.id]=n
    defs[k]=d
amap={"p1_itf":"p1_itf","p1_itf_features":"p1_itf","p2":"p2","p4":"p4","p6":"p6"}
def refs(k,node):
    out=set(); ext=set()
    for x in ast.walk(node):
        if isinstance(x,ast.Attribute) and isinstance(x.value,ast.Name) and x.value.id in amap:
            out.add((amap[x.value.id],x.attr))
        elif isinstance(x,ast.Name) and x.id in defs[k]:
            out.add((k,x.id))
        elif isinstance(x,ast.Attribute) and isinstance(x.value,ast.Name) and x.value.id in("crl","oshares_live"):
            ext.add(x.value.id+"."+x.attr)
        elif isinstance(x,ast.ImportFrom) and x.module in("p1_itf_features",):
            for a in x.names: out.add(("p1_itf",a.name))
    return out,ext
seeds=[tuple(s.split(".")) for s in sys.argv[1:]]
seen=set(); stack=list(seeds); ext_all=set()
while stack:
    s=stack.pop()
    if s in seen: continue
    if s[1] not in defs[s[0]]: print("MISSING",s); continue
    seen.add(s)
    r,e=refs(s[0],defs[s[0]][s[1]]); ext_all|=e
    stack+= [x for x in r if x not in seen]
for k in mods:
    items=sorted([n for (m,n) in seen if m==k], key=lambda n: defs[k][n].lineno)
    tot=sum(defs[k][n].end_lineno-defs[k][n].lineno+1 for n in items)
    print(k,tot,"lines:",[(n,defs[k][n].lineno) for n in items])
print("EXT",sorted(ext_all))
