"""Keep only factual mission objectives from external walkthroughs."""
from pathlib import Path
import json

path=Path(__file__).resolve().parents[1]/'data/side-mission-research.json'
data=json.loads(path.read_text(encoding='utf-8'))
data['records']=[{'url':item['url'],'objectives':item['objectives']} for item in data['records']]
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
