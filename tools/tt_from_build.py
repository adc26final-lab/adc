# 1216판부터: 시간분배표 build16.py 결과(d16_N.json) → timetable_1216.json (PDF에서 다시 뽑지 않음). project-files timetable-mustsay/tools/1216 참고
import json
old=json.load(open('/home/user/adc/timetable_1212.json'))
cases=[]
for n in '123456789':
    for c in json.load(open(f'/tmp/w/d16_{n}.json')):
        used=[b['stage'] for b in c['blocks']]
        bl=[];mu=[]
        for b in c['blocks']:
            bl.append({'no':b['no'],'stage':b['stage'],'name':b['name'],'star':b['star'],'start':b['start'],'end':b['end'],'sec':b['sec'],'todo':b['todo'],'kw':b['kw'],'key':b['key'],'mk':[k for k in b['kw'] if k in set(b['mk'])]})
            for m in b['musts']: mu.append({'b':b['no'],'tag':m['tag'],'en':m['en'],'ko':m['ko']})
        cases.append({'code':c['code'],'subj':int(n),'title':c['title'],'cluster':c['cluster'],'doc':c['doc'][:110],'empty':[s for s in c['scheme'] if s not in used],'blocks':bl,'musts':mu,'never':c['never']})
out={'kind':old['kind'],'rev':20261216,'src':'시간분배표_MustSay_1216.pdf 9개와 같은 데이터 (원본 1·2·3 12/16 현재판 · 튜터 대조 Must-say 반영)','scheme':old['scheme'],'cases':cases}
json.dump(out,open('/tmp/w/timetable_new.json','w'),ensure_ascii=False,separators=(',',':'))
oc={c['code']:c for c in old['cases']}
print(len(cases),'cases',sum(len(c['blocks']) for c in cases),'blocks',sum(len(b['kw']) for c in cases for b in c['blocks']),'kw',sum(len(c['musts']) for c in cases),'musts')
for c in cases:
    o=oc.get(c['code'])
    if not o: print('NEW',c['code']);continue
    for k in ('title','cluster','empty'):
        if o[k]!=c[k]: print('diff',c['code'],k,o[k],'->',c[k])
    if o['never']!=c['never']: print('never diff',c['code'])
    if o['doc'][:60]!=c['doc'][:60]: print('doc diff',c['code'],o['doc'][:50],'|',c['doc'][:50])
