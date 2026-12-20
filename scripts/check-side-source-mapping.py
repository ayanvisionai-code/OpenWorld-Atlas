import ast, difflib, json, re
from pathlib import Path

root=Path(__file__).resolve().parents[1]
tree=ast.parse((root/'scripts/build-mission-update.py').read_text(encoding='utf-8'))
roster=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(getattr(a,'id','')=='ROSTER' for a in n.targets))
guide_node=next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(getattr(a,'id','')=='GUIDES' for a in n.targets))
existing={next(ast.literal_eval(k.value) for k in call.keywords if k.arg=='name') for call in guide_node.elts}
names=[x for groups in roster.values() for string in groups.values() for x in string.split('|') if x not in existing]
records=json.loads((root/'data/side-mission-sources-clean.json').read_text(encoding='utf-8'))['records']
def norm(x): return re.sub('[^a-z0-9]','',x.lower())
for name in names:
    matches=sorted(records,key=lambda r:difflib.SequenceMatcher(None,norm(name),norm(r['name'])).ratio(),reverse=True)
    score=difflib.SequenceMatcher(None,norm(name),norm(matches[0]['name'])).ratio()
    print(f'{score:.2f} {name} => {matches[0]["name"]}')
print('existing',len(existing),'missing',len(names),'records',len(records))
