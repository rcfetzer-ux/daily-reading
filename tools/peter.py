# Cleans M. R. James's 1924 translation (Ethiopic text) out of the archive.org scan: peter.py pet.txt out.json
import re,json,sys
P=[re.sub(r'\s+',' ',p).strip() for p in re.split(r'\n\s*\n',open(sys.argv[1]).read())];P=[p for p in P if p]
a=next(i for i,p in enumerate(P) if p.startswith('The Second Coming of Christ'));z=next(i for i,p in enumerate(P) if p.startswith('And we prayed and went down'))
L=[]
for p in P[a:z+1]:
  if re.match(r'http|\d+/\d+$|The Apocalypse of Peter \(trans|\d+/\d+/20',p):continue
  if L and not re.search(r'[.?!)\]:;]$',L[-1]):L[-1]+=' '+p     # paragraph broken by a page
  else:L.append(p)
t='\n'.join(L)
def sub(a,b,n=1):
  global t
  assert t.count(a)>=1,a
  t=t.replace(a,b)
# words James supplies inside brackets that belong to the reading
for k in ['(which Christ revealed unto Peter)','(Peter)','(Suffer us)','[whom our fathers did praise]','[and soul and spirit]','(object of)','[These are the worshippers of idols]','[And this that dieth, that is sown as seed in the earth, and shall become alive and be restored unto life, is man. Probably a gloss.]']:
  sub(k,k[1:-1].replace(' Probably a gloss.',''))
sub('for ever (everyone according to his transgression)','for ever, everyone according to his transgression')
t=re.sub(r'\(This is very corrupt.*?Greek\.\)','',t);t=t.replace('(sufferings) ','').replace('(or city) ','')
sub('(persuasions ?)','persuasions');sub('(shall be a brazier ?) . . .','shall be a brazier,')
t=re.sub(r' \(probably: The heaven shall turn.*?affright the world\.','.',t)
t=re.sub(r'\(corrupt sentences follow.*?doubtfully: (.*?)\)\.',r'. \1.',t)
t=re.sub(r'\(Duensing omits the next.*?render thus: and (.*?)\)',lambda m:'And '+m[1],t)
t=re.sub(r'great and full \(of \. \. \)','great and full.',t)
t=re.sub(r'\s*\.(?: \.)+|\s*\.{3,}',' …',t)
t=re.sub(r'\([^()]*\)|\[[^\[\]]*\]','',t)
for a_,b_ in [('lam the Christ','I am the Christ'),('seta crown','set a crown'),('undErstood','understood'),('injoints','in joints'),('hairthereon','hair thereon'),('itfloweth','it floweth'),('hastgiven','hast given'),('oftheirown','of their own'),('theirfaces','their faces'),('witst','wits'),('rairment','raiment'),('a]l','all'),('fig- tree','fig-tree'),('behold the','behold the')]:
  t=t.replace(a_,b_)
t=re.sub(r' +([.,;:?!])',r'\1',t);t=re.sub(r'[ ]+',' ',t);t=re.sub(r'\.\.+','.',t)
starts=['The Second Coming','And ye, take ye','And he showed me in his right','Behold now what shall come','And this shall come at the day','Then shall they all behold me','Then shall men and women come','And near by this flame','Ezrael the angel of wrath','And into another place hard by','And there shall be another place','And hard by this place of torment','Thereafter shall the angels bring','Then will I give unto mine elect','And my Lord Jesus Christ our King','And I drew near unto the Lord','And behold, suddenly there came']
pos=[t.index(s) for s in starts];assert pos==sorted(pos);C=[]
for i,p in enumerate(pos):
  seg=t[p:(pos+[len(t)])[i+1]];V=[]
  for para in filter(None,(q.strip() for q in seg.split('\n'))):
    cur=''
    for s in re.split(r'(?<=[.?!]) (?=[A-Z])',para):
      if len(cur.split())>60:V.append(cur);cur=''
      cur+=(' ' if cur else '')+s
    V.append(cur)
  C.append(dict(n=i+1,verses=[dict(n=k+1,t=v) for k,v in enumerate(V)]))
json.dump(dict(name='Apocalypse of Peter',translation='M. R. James, 1924',chapters=C),open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
