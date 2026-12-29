"""Offline review cues only. No automatic replacements."""
import sys,re,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
rules={
"过程":r"作业|老师|评分|得分|课程设计|题目要求|按.{0,5}要求|附件|提示词|本次任务|可直接提交|已为您|上一轮|最终版|待补|\b(?:assignment|rubric|as requested|deliverables?|provided file|your prompt|TODO)\b",
"辩解":r"值得(?:注意|强调)|需要(?:指出|说明|强调)|仅供参考|不能据此|不意味着|并非|而非|并不代表|绝不|旨在说明|we do not claim|should be (?:noted|emphasi[sz]ed)|may (?:possibly|potentially)|does not imply",
"空评":r"充分体现|有力支撑|意义重大|显著提升|赋能|综上所述|delve into|pivotal|underscores|groundbreaking"
}
def parts(path):
    ext=path.suffix.lower()
    if ext in ('.docx','.pptx'):
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if not name.endswith('.xml') or not name.startswith(('word/','ppt/','docProps/')): continue
                root=ET.fromstring(z.read(name))
                for i,p in enumerate(root.iter(),1):
                    tag=p.tag.split('}')[-1]
                    if tag=='p' or name.startswith('docProps/') and len(p)==0:
                        yield f'{name}@{i}', ''.join(p.itertext())
                    for k,v in p.attrib.items():
                        if k.split('}')[-1] in ('descr','title','name'): yield f'{name}@{i}',v
    elif ext=='.svg':
        for i,p in enumerate(ET.parse(path).iter(),1):
            if p.tag.split('}')[-1] in ('text','title','desc'): yield i,''.join(p.itertext())
    elif ext in ('.txt','.md','.tex','.csv'):
        yield from enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1)
    else: raise ValueError('Unsupported format: '+ext)
def scan(path):
    for loc,s in parts(path):
        for kind,rx in rules.items():
            for m in re.finditer(rx,s,re.I):
                yield loc,kind,m.group(),s[max(0,m.start()-25):m.end()+25]
if __name__=='__main__':
    if not sys.argv[1:]: sys.exit('check.py FILE [FILE ...]')
    for arg in sys.argv[1:]:
        hits=list(scan(Path(arg)))
        print(arg,len(hits),'candidates, manual review required')
        for hit in hits: print(*hit,sep=' | ')
