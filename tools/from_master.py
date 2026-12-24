#!/usr/bin/env python3
"""python3 tools/from_master.py MASTER_shows.json YYYY-MM-DD
Writes the public shows.json (confirmed exhibitions only) and checked.json, checks them, then rebuilds the pages."""
import json,sys,os,re,subprocess,datetime
def public(M):
    # confirmed exhibitions, plus one grey 'not checked yet' pin for each gallery that has nothing confirmed
    S=[{k:v for k,v in s.items() if k!='chk' and not(k=='al' and v=='Dates not checked yet')} for s in M if s.get('ok') and not s.get('ev')];key=lambda s:(s['ad'],s['pc'],s['g'].split()[0].strip(','));seen={key(s) for s in S}|{(s['g'],s['pc']) for s in S}
    for s in M:
        if s.get('ok') or s.get('ev') or key(s) in seen or (s['g'],s['pc']) in seen:continue
        seen.add(key(s));S.append(dict(id=s['id'],g=s['g'],t='Exhibition not checked yet',ad=s['ad'],pc=s['pc'],hood=s['hood'],s='',e='2099-12-31',h='',web=s['web'],ok=0,re=None,note='',ll=s['ll'],v=s.get('v',20),al='Dates not checked yet',chk=1))
    return S
def main():
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));M=json.load(open(sys.argv[1]));day=sys.argv[2];datetime.date.fromisoformat(day);os.chdir(R)
    S=public(M);old=json.load(open('shows.json'));bad=[]
    H='mayfair fitzrovia bloomsbury clerkenwell shoreditch east marylebone west southbank south kensington north richmond southwest ealing'.split()
    if len({s['id'] for s in M})!=len(M):bad.append('ids are not unique')
    if len(S)<len(old)*2/3:bad.append(f'only {len(S)} shows, there were {len(old)}')
    for s in S:
        f=lambda m:bad.append(s.get('id','?')+': '+m)
        for k in('id','g','t','ad','pc','hood','web','ll'):
            if not s.get(k):f('no '+k)
        if s.get('hood') not in H:f('unknown hood')
        if not str(s.get('web')).startswith('https://'):f('web')
        if re.search(r'[<>]',s['g']+s['t']+s['ad']+(s.get('note') or '')+(s.get('al') or '')):f('< or > in text')
        a,b=s.get('ll',[0,0]);
        if not(51.2<a<51.8 and -.6<b<.3):f('position')
        for k in('s','e','re','cs'):
            if s.get(k):
                try:datetime.date.fromisoformat(s[k])
                except ValueError:f('date '+k)
        if not s.get('none') and not s.get('e'):f('no end date')
        if s.get('s') and s.get('e') and s['s']>s['e']:f('starts after it ends')
        if s.get('h') and not all(re.fullmatch(r'[0-6](-[0-6])?:\d+(\.5)?-\d+(\.5)?',p) for p in s['h'].split(';')):f('hours '+s['h'])
    if bad:sys.exit('NOTHING WAS CHANGED\n'+'\n'.join(bad))
    o={s['id'] for s in old};n={s['id'] for s in S}
    open('shows.json','w').write('[\n'+',\n'.join(json.dumps(s,ensure_ascii=False) for s in S)+'\n]\n');json.dump({'checked':day},open('checked.json','w'))
    subprocess.run([sys.executable,'tools/pages.py'],check=True);print('added',len(n-o),sorted(n-o));print('removed',len(o-n),sorted(o-n))
if __name__=='__main__':main()
