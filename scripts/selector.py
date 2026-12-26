"""Print the phone's sensormode-selector rules (JSON with comments) as a tree."""
import json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
t=open(sys.argv[1],encoding='utf-8').read()
t=re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/',lambda m:m.group(1) or '',t,flags=re.S)
t=re.sub(r',(\s*[}\]])',r'\1',t); d=json.loads(t)
def walk(n,dep):
    for r in n:
        p=r.get('Parameter'); c=r.get('Condition',[])
        print('| '*dep+r.get('Type','?')+(' '+'.'.join(p).replace('org.codeaurora.qcamera3.','') if p else '')+' '+','.join(map(str,c[1:]))+(f" => {r['Result']}" if 'Result' in r else ''))
        walk(r.get('UsecaseSelector',[]),dep+1)
if len(sys.argv)>2: walk(d['UsecaseSelector'],0)
else:
    for k,v in d.items():
        if k!='UsecaseSelector': print(k, json.dumps(v,ensure_ascii=False)[:200] if not isinstance(v,list) else f'[{len(v)}]'); 
        if isinstance(v,list) and k!='UsecaseSelector':
            for x in v: print('   ',json.dumps(x,ensure_ascii=False)[:330])
