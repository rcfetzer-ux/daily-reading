# Builds w/00.json..52.json from the WEB text (USFX) and the M'Cheyne calendar.
# usage: build.py web.xml planA.json outdir
import re,json,sys
x=open(sys.argv[1],encoding='utf8').read();plan=json.load(open(sys.argv[2]));out=sys.argv[3]
def book(b):
  s=x[x.index('<book id="%s"'%b):];return s[:s.index('</book>')]
TOK=re.compile(r'<(/?)(\w+)([^>]*?)(/?)>|([^<]+)')
def parse(s):
  """-> {chapter:[[style,verse or '',text],...]}; a block's first segment carries its style, '+' continues it"""
  s=re.sub(r'<(f|x)\b[^>]*>.*?</\1>','',s,flags=re.S).replace('⌃','')
  ch={};c=None;v='';sty='p';new=True;skip=False;head=None
  def add(t):
    nonlocal new
    if c is None or skip:return
    t=re.sub(r'\s+',' ',t)
    L=ch[c]
    if not t.strip() and (new or not L):return
    if new or not L: L.append([sty,v,t.lstrip()]);new=False
    elif L[-1][1]==v and L[-1][0]!='h': L[-1][2]+=t
    else: L.append(['+',v,t])
  for m in TOK.finditer(s):
    end,tag,at,_,txt=m.groups()
    if txt: add(txt);continue
    a=dict(re.findall(r'(\w+)="([^"]*)"',at))
    if tag=='c': c=int(a['id']);ch[c]=[];v='';new=True;sty='p'
    elif tag=='v': v=a['id']
    elif tag in('p','q','d'):
      skip=False
      if not end:
        f=a.get('sfm','');new=True
        sty='q2' if tag=='q' and a.get('level','1')!='1' else 'q' if tag=='q' else 'd' if tag=='d' else {'ms':'h','sp':'h','m':'m','nb':'m'}.get(f,'p')
        if f in('mt','is','ip','mte'):skip=True
      else:new=True;sty='p'
    elif tag=='b': new=True; c and ch[c] and ch[c].append(['b','',''])
    elif tag in('cl','cp','h','toc','id','vp'): skip=not end
  for L in ch.values():
    while L and L[-1][0]=='b':L.pop()
  return ch
B={};
def get(b):
  if b not in B:B[b]=parse(book(b))
  return B[b]
# --- early Christian writings (tools/early/*.json) share the same [style, verse, text] shape
import os
E=os.path.join(os.path.dirname(os.path.abspath(__file__)),'early')
HER={} # continuous chapter -> (part name, chapter within the part, chapters in the part)
def tidy(t):return re.sub(r'\s+',' ',t.replace('&gt;','.').replace('*','').replace('_','').replace('--','—').replace(' ?','?')).strip()+' '
def early(code,f):
  D=json.load(open(os.path.join(E,f+'.json'),encoding='utf8'));out={};n=0
  for c in D['chapters']:
    groups=[]
    for v in c['verses']:
      if code=='HER':
        a,q=re.match(r'(\d+)(?:\[\d+\])?:(\d+)',v['l']).groups()
      else:a,q=str(c['n']),str(v['n'])
      if not groups or groups[-1][0]!=a:groups.append((a,[]))
      groups[-1][1].append((q,tidy(v['t'])))
    for k,(a,V) in enumerate(groups):
      if code=='HER':
        n+=1;g=n;assert int(a)==k+1 or len(groups)==1,(c['title'],a);HER[g]=(c['title'],k+1,len(groups))
      else:g=c['n']
      L=[];w=99
      if c.get('heading') and k==0:L.append(['p','',tidy(c['heading'])])
      for q,t in V:
        new=w>=70 or code in('HER','PET');L.append(['p' if new else '+',q,t]);w=(0 if new else w)+len(t.split())
      assert len({q for q,_ in V})==len(V),(f,c['n'],[q for q,_ in V])
      out[g]=L
  B[code]=out
for a in [('1CL','1-clement'),('2CL','2-clement'),('DID','didache'),('BRN','barnabas'),('PET','peter'),('HER','hermas')]:early(*a)
# --- the 66 books: Berean Standard Bible (tools/bsb/*.usfm)
import glob
def usfm(t):
  t=re.sub(r'\\f .*?\\f\*','',t,flags=re.S).replace('\u02bc','’');t=re.sub(r'\\\+?nd\*','',t);t=re.sub(r'\\\+?nd ','',t)
  ch={};c=None;v='';sty='p';new=True
  M={'q1':'q','q2':'q2','qr':'q2','li1':'q','li2':'q2','d':'d','m':'m','p':'p','pmo':'p','pi1':'p','pc':'p','s1':'h','s2':'h','qa':'h','ms':'h','b':'b'}
  for m in re.finditer(r'\\([a-z]+\d?) ?([^\\]*)',t):
    k,x=m.groups();x=re.sub(r'\s+',' ',x)
    if k=='c':c=int(x);ch[c]=[];v='';new=True;sty='p';continue
    if c is None or k in('r','mr'):continue
    if k=='v':v,x=re.match(r'(\d+)\s*(.*)',x,re.S).groups()
    elif k=='b':ch[c].append(['b','','']);new=True;continue
    else:
      sty=M[k];new=True
      if sty=='h':ch[c].append(['h','',x.strip()]);sty='p';continue
    if not x.strip():continue
    x=x.strip()+' ';ch[c].append([sty if new else '+',v,x]);new=False
  return ch
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bsb','*.usfm')):
  B[os.path.basename(f)[2:5]]=usfm(open(f,encoding='utf8').read())
num=lambda v:int(re.match(r'\d+',v)[0]) if v else 0
def passage(b,c,lo=1,hi=999):
  L=get(b)[c];r=[];started=False;cur='p'
  for st,v,t in L:
    if st!='+':cur=st
    n=num(v) if v else (num(next((w for s2,w,_ in L[L.index([st,v,t]):] if w),'1')) if st in('h','b','d') else 0)
    if lo<=max(n,1)<=hi:
      if not r and st=='+':st=cur if cur in('q','q2') else 'p'
      r.append([st,v,t])
  while r and r[-1][0]in('b','h'):r.pop()
  while r and r[0][0]=='b':r.pop(0)
  assert r,(b,c,lo,hi);return r
words=lambda r:sum(len(t.split()) for _,_,t in r)
N=dict(zip("Genesis Exodus Leviticus Numbers Deuteronomy Joshua Judges Ruth 1Samuel 2Samuel 1Kings 2Kings 1Chronicles 2Chronicles Ezra Nehemiah Esther Job Psalms Proverbs Ecclesiastes SongofSongs Isaiah Jeremiah Lamentations Ezekiel Daniel Hosea Joel Amos Obadiah Jonah Micah Nahum Habakkuk Zephaniah Haggai Zechariah Malachi Matthew Mark Luke John Acts Romans 1Corinthians 2Corinthians Galatians Ephesians Philippians Colossians 1Thessalonians 2Thessalonians 1Timothy 2Timothy Titus Philemon Hebrews James 1Peter 2Peter 1John 2John 3John Jude Revelation".split(),
"GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split()))
N['SongofSolomon']='SNG'
ONE={'OBA','PHM','2JN','3JN','JUD'}
seen={}
def ref(r):
  m=re.match(r'(.+?)(?: (\d[\d:,\- ]*))?$',r);name=m[1];b=N[name.replace(' ','')];sp=(m[2]or'1').replace(' ','')
  R=[]
  if m2:=re.fullmatch(r'(\d+):(\d+)-(\d+):(\d+)',sp):
    a,p,c,q=map(int,m2.groups());R=[(k,p if k==a else 1,q if k==c else 999) for k in range(a,c+1)]
  elif m2:=re.fullmatch(r'(\d+):(\d+)-(\d+)',sp):R=[tuple(map(int,m2.groups()))]
  elif m2:=re.fullmatch(r'(\d+)-(\d+)',sp):R=[(k,1,999) for k in range(int(m2[1]),int(m2[2])+1)]
  else:R=[(int(k),1,999) for k in sp.split(',')]
  multi=len(R)>1;T=[]
  for c,p,q in R:
    if multi:T.append(['c','',('Psalm ' if b=='PSA' else 'Chapter ')+str(c)])
    T+=passage(b,c,p,q)
    for st,v,t in passage(b,c,p,q):
      if v:seen.setdefault((b,c,v),set()).add(cur)
  name={'Psalms':'Psalm' if not(multi) else 'Psalms','Song of Songs':'Song of Solomon'}.get(name,name)
  sp2='' if b in ONE else ' '+sp.replace(',',' and ').replace('-','–')
  link=('Psalm' if b=='PSA' else name)+('' if b in ONE else ' '+sp)
  return dict(t=name+sp2,a='ESV',l=link,x=T)
# --- deuterocanonical portions ---
DN={'TOB':('Tobit','Tob'),'JDT':('Judith','Jdt'),'WIS':('Wisdom','Wis'),'SIR':('Sirach','Sir'),'BAR':('Baruch','Bar'),'LJE':('Letter of Jeremiah','LetJer'),'S3Y':('Song of the Three','SongThr'),'SUS':('Susanna','Sus'),'BEL':('Bel and the Dragon','Bel'),'1MA':('1 Maccabees','1Mac'),'2MA':('2 Maccabees','2Mac'),'1CL':('1 Clement',''),'2CL':('2 Clement',''),'DID':('Didache',''),'BRN':('Barnabas',''),'PET':('Apocalypse of Peter',''),'HER':('Hermas','')}
EARLY={'1CL','2CL','DID','BRN','PET','HER'} # Logos has no published passage link for these
def hname(a,b):
  (p,i,n),(q,j,m)=HER[a],HER[b]
  if p==q:return p+('' if i==1 and j==n else ':%d'%i if i==j else ':%d–%d'%(i,j))
  x=p if i==1 else '%s:%d'%(p,i);y=q if j==m else '%s:%d'%(q,j)
  kp,kq=p.split()[0],q.split()[0]
  if kp==kq and ':' not in x+y:return kp+'s '+x.split()[1]+'–'+y.split()[1]
  return x+' to '+(y.split()[1] if kp==kq else y)
def split(books,days):
  V=[] # verses: book,chap,verse,words,cost of cutting after it
  for b in books:
    for c,L in get(b).items():
      vs=[]
      for i,(st,v,t) in enumerate(L):
        if not v:continue
        if not vs or vs[-1][2]!=num(v):
          if vs and st in('p','m') or vs and L[i-1][0]=='b':vs[-1][4]=0
          vs.append([b,c,num(v),0,1])
        vs[-1][3]+=len(t.split())
      for z in vs:
        if z[4] and re.search(r'[.!?][”’"]*\s*$',' '.join(t for _,v,t in L if v and num(v)==z[2])):z[4]=.35
      vs[-1][4]=-.6;V+=vs
  n=len(V);P=[0]
  for z in V:P.append(P[-1]+z[3])
  T=P[-1]/days;INF=1e18
  lastof={i for i in range(n) if i==n-1 or V[i][:2]!=V[i+1][:2]}
  D=[[INF]*(n+1) for _ in range(days+1)];K=[[0]*(n+1) for _ in range(days+1)];D[0][0]=0
  for d in range(1,days+1):
    for j in range(1,n+1):
      for i in range(j-1,-1,-1):
        w=P[j]-P[i]
        if w>T*2.6 and j-i>1:break
        if D[d-1][i]>=INF:continue
        if V[i][:2]!=V[j-1][:2] and not((i==0 or i-1 in lastof) and j-1 in lastof and V[i][0]==V[j-1][0]):continue
        k=D[d-1][i]+((w-T)/T)**2+.25*V[j-1][4]
        if k<D[d][j]:D[d][j]=k;K[d][j]=i
  cuts=[];j=n
  for d in range(days,0,-1):i=K[d][j];cuts.append((i,j));j=i
  res=[]
  for i,j in cuts[::-1]:
    b,c1,v1=V[i][:3];c2,v2=V[j-1][1:3];nm,lg=DN[b];one=b in('LJE','S3Y','SUS','BEL')
    whole=(i==0 or i-1 in lastof) and j-1 in lastof;tx=[]
    for c in range(c1,c2+1):
      if c2>c1:tx.append(['c','',HER[c][0]+(', chapter %d'%HER[c][1] if HER[c][2]>1 else '') if b=='HER' else 'Chapter %d'%c])
      tx+=passage(b,c,v1 if c==c1 else 1,v2 if c==c2 else 999)
    if b=='LJE':s='%d–%d'%(v1,v2);L='LetJer6.%d-%d'%(v1,v2)
    elif one:s='' if whole else '%d–%d'%(v1,v2);L=lg+('1.%d-%d'%(v1,v2));
    elif whole:s=str(c1)+('–%d'%c2 if c2>c1 else '');L=lg+str(c1)+('-%d'%c2 if c2>c1 else '')
    else:s='%d:%d'%(c1,v1)+('–%d'%v2 if v2>v1 else '');L=lg+'%d.%d'%(c1,v1)+('-%d'%v2 if v2>v1 else '')
    if b in EARLY:L=''
    if b=='HER':
      s=hname(c1,c2)
      if not whole:s=(HER[c1][0]+':%d'%HER[c1][1] if HER[c1][2]>1 else HER[c1][0])+', verses %d–%d'%(v1,v2)
      nm='Hermas,'
    res.append(dict(t=(nm+' '+s).strip(),a='Logos',l=L,x=tx))
  for b in books:
    for c in get(b):
      assert {v for _,v,_ in get(b)[c] if v}=={v for z,(i,j) in zip(res,cuts[::-1]) if V[i][0]==b for _,v,_ in z['x'] if v and V[i][1]<=c<=V[j-1][1]}|set() or len(get(b))>1,(b,c)
  assert sum(words(r['x'])-sum(len(t.split()) for s,_,t in r['x'] if s in'ch') for r in res)>=P[-1]
  return res
fifth={}
def put(d,books,to):
  assert not set(range(d,to+1))&set(fifth),d
  for k,r in enumerate(split(books,to-d+1)):fifth[d+k]=r
put(1,['TOB'],23);put(33,['JDT','WIS','SIR','1MA','2MA','1CL'],240);put(241,['BAR','LJE'],250)
put(251,['2CL','DID','BRN','PET'],290);put(291,['S3Y'],294);put(295,['SUS'],297);put(298,['BEL'],300);put(301,['HER'],365)
def esg(c,v):return ''.join(t for _,w,t in get('ESG')[c] if w==str(v))
def br(c,v):return re.sub(r'\s-\s',' ',re.search(r'\[(.*)\]',esg(c,v),re.S)[1]).strip()
for d,name,L,t in [(24,'A','11.2-12.6',br(1,1)),(26,'B','13.1-7',br(3,13)),(27,'C','13.8-14.19',br(4,17)),(28,'D','15.1-16',esg(5,1)+' '+esg(5,2)),(31,'E','16.1-24',br(8,13)),(32,'F','10.4-11.1',br(10,3))]:
  S=re.split(r'(?<=[.!?”]) (?=[A-Z“])',t);P=['']
  for s in S:
    if len(P[-1].split())>75:P.append('')
    P[-1]+=' '*bool(P[-1])+s
  fifth[d]=dict(t='Esther, Addition '+name,a='Logos',l='AddEsth'+L,x=[['p','',p] for p in P])
# Sirach's prologue opens the book
pr=re.sub(r'<(f|x)\b.*?</\1>','',book('SIR'),flags=re.S);pr=pr[:pr.index('<c id')]
pr=[re.sub(r'\s+',' ',re.sub('<[^>]+>','',p)).strip().replace('⌃','') for p in re.findall(r'<p sfm="ip">(.*?)</p>',pr,re.S)]
d=min(k for k,r in fifth.items() if r['t'].startswith('Sirach'))
fifth[d]['x']=[['h','','Prologue']]+[['p','',p] for p in pr]+[['h','',fifth[d]['t']]]+fifth[d]['x'];fifth[d]['t']+=' and prologue'
days=[]
for i,row in enumerate(plan):
  cur=i+1;R=[ref(r) for r in row]+([fifth[cur]] if cur in fifth else [])
  for r in R:r['m']=max(1,round(words(r['x'])/220))
  days.append(R)
for w in range(53):
  with open('%s/%02d.json'%(out,w),'w',encoding='utf8') as f:
    f.write('[\n'+',\n'.join(json.dumps(d,ensure_ascii=False,separators=(',',':')) for d in days[w*7:w*7+7])+'\n]\n')
if __name__=='__main__':
  from collections import Counter
  OT=list(N.values())[:39]
  miss=Counter()
  for b in set(N.values()):
    want=1 if b in OT and b!='PSA' else 2
    for c,L in get(b).items():
      for v in {v for _,v,_ in L if v}:
        k=len(seen.get((b,c,v),()))
        if k!=want:miss[(b,c,k)]+=1
  print('coverage exceptions',dict(miss))
  for d in sorted(fifth):print(d,fifth[d]['t'],words(fifth[d]['x']),fifth[d]['l'],end=' | ')
  m=[sum(r['m'] for r in D) for D in days];print('\nmin/day avg',sum(m)/365,max(m))
  for b in DN:
    a=sum(len(t.split()) for L in get(b).values() for s,_,t in L if s!='h');z=sum(len(t.split()) for r in fifth.values() if r['t'].startswith(DN[b][0]) for s,v,t in r['x'] if v);print(b,a,z,end='; ')
