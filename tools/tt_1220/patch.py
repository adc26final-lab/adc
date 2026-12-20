import json,re,sys,copy
sys.path.insert(0,'/tmp/p20')
from spec import KW,MUST,UNSTAR,TODO_FIX
SRC='/home/user/adc26final-lab/adc/timetable_1216.json'
T=json.load(open(SRC));OLD=copy.deepcopy(T)
C=json.load(open('/tmp/w/cases.json'));bydoc={c['title'][:110]:c for c in C}
def tl(s): return re.sub(r'\s*\[[^\]]*\]','',s).strip()
def nm(s): return re.sub(r'[^a-z0-9]','',tl(s).lower())
def sents(s): return [x for x in re.split(r'(?<=[.?!])\s*(?=[A-Z"“])',tl(s).strip()) if x.strip()]
def kosents(s): return [x for x in re.split(r'(?<=[.?!])\s+',s.strip()) if x.strip()]
warn=[]
KO={"I see you haven't seen a GP for years. Can I ask why?":'몇 년째 GP에 안 가셨네요. 이유를 여쭤봐도 될까요?','It is root treated. It is brittle.':'신경치료가 돼 있어서 잘 부서져요.','The bone problem could already be there.':'뼈 문제가 이미 있을 수도 있어요.',"I'll see you again in two weeks. If it's still there, I'll refer you for a biopsy.":'2주 뒤에 다시 뵐게요. 그래도 남아 있으면 조직검사를 위해 의뢰할게요.'}
for t in T['cases']:
    code=t['code'];c=bydoc[t['doc']];bl=[b for b in c['blocks'] if b['rows']]
    newm=[]
    for i,tb in enumerate(t['blocks']):
        bn=i+1;b=bl[i];key=(code,bn)
        # todo ← 현재 대본 「할 일」
        td=b['info'].get('할 일','').replace('\n',' ').strip()
        if key in TODO_FIX:
            o,n=TODO_FIX[key];assert o in td,key;td=td.replace(o,n)
        if td: tb['todo']=td
        # key ← 대본에 없으면 핵심 대사 첫 줄
        alltext=' '.join(nm(r[1]) for r in b['rows'])
        if any(nm(x) not in alltext for x in sents(tb['key'])):
            tb['key']=b['info'].get('핵심 대사','').split('\n')[0].strip();warn.append(f'key updated {code} b{bn}: {tb["key"]}')
        ms=[m for m in t['musts'] if m['b']==bn]
        kw=list(tb['kw']);ren={}
        for op in KW.get(key,[]):
            if op[0]=='del': assert op[1] in kw,(key,op);kw.remove(op[1])
            elif op[0]=='ren': assert op[1] in kw,(key,op);kw[kw.index(op[1])]=op[2];ren[op[1]]=op[2]
            elif op[0]=='merge':
                for o in op[1]: assert o in kw,(key,op,o)
                p=min(kw.index(o) for o in op[1]);kw=[k for k in kw if k not in op[1]];kw.insert(p,op[2])
                for o in op[1]: ren[o]=op[2]
            elif op[0]=='add': assert op[2] in kw,(key,op);kw.insert(kw.index(op[2])+1,op[1])
        assert len(kw)==len(set(kw)),(key,kw)
        if key in MUST:
            oldko={m['en']:m['ko'] for m in ms}
            out=[]
            for tag,en in MUST[key]:
                if en in KO: ko=KO[en]
                elif en in oldko: ko=oldko[en]
                else:
                    # 뭉친 옛 Must-say의 한국어를 문장 수가 같으면 그대로 나눠 쓰고, 아니면 대본 줄의 한국어
                    ko=None
                    for m in ms:
                        es=sents(m['en']);ks=kosents(m['ko']);xs=sents(en)
                        if len(es)==len(ks) and all(x in es for x in xs):
                            ko=' '.join(ks[es.index(x)] for x in xs);break
                    if ko is None:
                        rows=[];
                        for x in sents(en):
                            r=[r for r in b['rows'] if nm(x) in nm(r[1])];assert r,(key,x)
                            if r[0] not in rows: rows.append(r[0])
                        ko=' '.join(r[2] for r in rows);warn.append(f'ko from rows {code} b{bn}: {en} => {ko}')
                out.append({'b':bn,'tag':tag,'en':en,'ko':ko})
            ms=out
        else:
            for m in ms: m['tag']=ren.get(m['tag'],m['tag'])
        for m in ms:
            assert m['tag'] in kw,(key,m['tag'])
            for x in sents(m['en']): assert nm(x) in alltext,('must not in script',key,x)
        tb['kw']=kw;tb['mk']=[k for k in kw if k in {m['tag'] for m in ms}]
        newm+=ms
    t['musts']=newm
T['rev']=20261220
T['src']='원본 1·2·3 12/20 현재판 기준 · 12/17 평가 권장안 반영 (키워드 중복 정리 · 뭉친 Must-say 나누기 · 대본과 어긋난 곳 수정)'
json.dump(T,open('/tmp/p20/timetable_1220.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(OLD,open('/tmp/p20/old.json','w'),ensure_ascii=False)
print('\n'.join(warn))
for nme,X in (('old',OLD),('new',T)):
    print(nme,len(X['cases']),'cases',sum(len(c['blocks']) for c in X['cases']),'blocks',sum(len(b['kw']) for c in X['cases'] for b in c['blocks']),'kw',sum(len(c['musts']) for c in X['cases']),'musts')
