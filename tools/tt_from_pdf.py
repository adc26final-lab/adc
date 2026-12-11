# 시간분배표_MustSay_{MMDD}.pdf 9개 → timetable_1212.json 원본 추출 (사용: python3 tools/tt_from_pdf.py <PDF 폴더> out.json; known.json = n3.json kw + spec_N.py 문자열). 이후 stage를 Cluster 틀 이름으로 맞추고 scheme을 붙여 저장.
import pdfplumber,sys,json,re,logging,glob,os
logging.disable(logging.WARNING)
def col(ch):
    c=ch.get('non_stroking_color') or (0,)
    return tuple(round(x,2) for x in c) if isinstance(c,(list,tuple)) else (round(c,2),)
RED=(0.7,0.15,0.12);BLUE=(0.04,0.34,0.82);NAVY=(0.1,0.24,0.48);INK=(0.13,0.13,0.13);GRAY3=(0.33,0.33,0.33);GRAY4=(0.4,0.4,0.4);ORANGE=(0.91,0.44,0.04)
def txt(page,bbox,cols=None):
    x0,t0,x1,b1=bbox
    def ok(o):
        if o.get('object_type')!='char': return False
        cx=(o['x0']+o['x1'])/2; cy=(o['top']+o['bottom'])/2
        if not (x0<=cx<=x1 and t0<=cy<=b1): return False
        return cols is None or col(o) in cols
    c=page.filter(ok)
    return (c.extract_text() or '').strip()
def flat(s): return re.sub(r'\s*\n\s*',' ',s or '').strip()
import collections
_CW=collections.Counter()
for _f in glob.glob('/mnt/project-files/knowledge/*.md')+['/mnt/project-files/timetable-mustsay/tools/n3.json','/mnt/project-files/timetable-mustsay/tools/never.json']:
    _CW.update(re.findall(r'[가-힣]+',open(_f,encoding='utf-8').read()))
_CP=collections.Counter()
def _pairs():
    pass
def kjoin(a,b):
    # a ends with hangul word wa, b starts with hangul word wb
    wa=re.search(r'([가-힣]+)$',a).group(1); wb=re.match(r'([가-힣]+)',b).group(1)
    j=_CW[wa+wb]; sep=min(_CW[wa],_CW[wb])
    return j>0 and (j*3>=sep or len(wa)==1 or len(wb)==1)
def joinwrap(s):
    L=[l.strip() for l in (s or '').split('\n') if l.strip()]
    o=''
    for l in L:
        if not o: o=l
        elif re.search(r'[A-Za-z0-9]-$',o) : o+=l
        elif re.search(r'[가-힣]$',o) and re.match(r'[가-힣]',l) and kjoin(o,l): o+=l
        else: o+=' '+l
    return re.sub(r'\s+',' ',o).strip()
def tsec(s):
    m=re.match(r'(\d+):(\d\d)',s or '');return int(m.group(1))*60+int(m.group(2)) if m else 0
KNOWN=set(json.load(open('/tmp/tt/known.json')))
def split_kw(s):
    s=joinwrap(s)
    P=[x.strip() for x in s.split(' · ') if x.strip()] if s else []
    out=[];i=0
    while i<len(P):
        best=1
        for j in range(len(P),i+1,-1):
            if ' · '.join(P[i:j]) in KNOWN: best=j-i;break
        out.append(' · '.join(P[i:i+best]));i+=best
    return out
out=[]
for f in sorted(glob.glob(sys.argv[1]+'/*_1212.pdf')):
    subj=os.path.basename(f).split('_')[0]
    pdf=pdfplumber.open(f)
    for pi in range(0,len(pdf.pages),2):
        p1=pdf.pages[pi];p2=pdf.pages[pi+1]
        full=p1.extract_text()
        m=re.search(r'^(\d-\d+[ab]?) · (.+)$',full,re.M)
        code,title=m.group(1),m.group(2).strip()
        m2=re.search(r'^(Cluster \d) · 대본: (.+)$',full,re.M)
        cluster,doc=m2.group(1),m2.group(2).strip()
        T=p1.find_tables()[0]
        blocks=[];stage=None;empties=[]
        for ri,row in enumerate(T.rows):
            cells=row.cells
            if ri==0: continue
            st=cells[0]
            if st:
                stt=txt(p1,st); stage=stt.split('\n')
                # stage name may wrap; time line is last line containing →
                tl=[l for l in stage if '→' in l or re.match(r'^\(\d+:\d\d\)$',l)]
                name=joinwrap(' '.join(l for l in stage if l not in tl))
                stage=name
            if cells[1] is None or (len(cells)>2 and cells[2] is None and cells[1] is not None and '세부 블록 없음' in txt(p1,cells[1])):
                empties.append(stage);continue
            nm=joinwrap(txt(p1,cells[1]))
            star=nm.startswith('★'); nm=nm.lstrip('★').strip()
            tm=joinwrap(txt(p1,cells[2])); a,b=[x.strip() for x in tm.split('→')]
            todo=joinwrap(txt(p1,cells[4],{INK}))
            kwall=txt(p1,cells[4],{RED,BLUE});kwb=txt(p1,cells[4],{BLUE})
            kw=split_kw(kwall)
            key=joinwrap(txt(p1,cells[5])).strip('“”')
            blocks.append({'no':len(blocks)+1,'stage':stage,'name':nm,'star':star,'start':tsec(a),'end':tsec(b),'sec':tsec(a)-tsec(b),'todo':todo,'kw':kw,'_kwb':joinwrap(kwb),'key':key})
        # page 2
        tabs=p2.find_tables()
        musts=[];never=[]
        circ='①②③④⑤⑥⑦⑧⑨⑩⑪⑫'
        cur=None
        tabs=sorted(tabs,key=lambda t:t.bbox[0])
        for row in tabs[0].rows[1:]:
            c=row.cells
            if len(c)<2 or c[1] is None: continue
            bn=txt(p2,c[0]).strip() if c[0] else ''
            if bn and bn[0] in circ: cur=circ.index(bn[0])+1
            tag=joinwrap(txt(p2,c[1],{BLUE}));en=joinwrap(txt(p2,c[1],{NAVY})).strip('“”')
            ko=joinwrap(txt(p2,c[1],{GRAY3}))
            musts.append({'b':cur,'tag':tag,'en':en,'ko':ko})
        if len(tabs)>1:
            for row in tabs[1].rows[1:]:
                c=row.cells[0]
                if not c: continue
                t=joinwrap(txt(p2,c,{INK})).lstrip('✕').strip();w=joinwrap(txt(p2,c,{GRAY4}))
                if t and 'Never-say 없음' not in t: never.append({'t':t,'why':w})
        # mk: keywords that are must tags
        for bl in blocks:
            tags={m['tag'] for m in musts if m['tag'] and m['b']==bl['no']}
            bl['mk']=[k for k in bl['kw'] if k in tags]
            if len(bl['mk'])!=len([t for t in tags if t in bl['_kwb']]) : pass
        out.append({'code':code,'subj':int(subj),'title':title,'cluster':cluster,'doc':doc,'empty':empties,'blocks':blocks,'musts':musts,'never':never})
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
print(len(out))
