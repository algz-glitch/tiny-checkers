import json,os,urllib.request as u
A=[];C=[]
for q in range(32):
 r=q>>2;f=q%4*2+(r&1)
 for v,e in(1,-1),(1,1),(-1,-1),(-1,1):
  r1,f1=r+v,f+e;r2,f2=r1+v,f1+e
  A.append(r1*4+f1//2 if 0<=r1<8 and 0<=f1<8 else-1)
  C.append(r2*4+f2//2 if 0<=r2<8 and 0<=f2<8 else-1)
E=[c-40 for c in b"'0,0(((')--*,//+.22/36627888((('"]
F=[c-40 for c in b'"(+%(.+%(.1+.41++14.+1.(%+.(%+("']
P=[0,0,0,0,0];U=[];T={}
n=g=0;x=z=False
def bits(m):
 while m:
  l=m&-m;m^=l;yield l.bit_length()-1
def dr(kg,s):return(0,1,2,3)if kg else(0,1)if s==0 else(2,3)
def cr(s,t):return s==0 and t>=28 or s==1 and t<4
def H(a,q,kg,ds,oc,tm,tk,s,o):
 aj=False
 for d in ds:
  ld=C[q*4+d]
  if ld<0 or(oc>>ld)&1:continue
  md=A[q*4+d]
  if not(tm>>md)&1:continue
  aj=True;t=tk|1<<md
  if not kg and cr(s,ld):o.append((a|ld<<5|1<<10,t))
  else:H(a,ld,kg,ds,oc&~(1<<md),tm&~(1<<md),t,s,o)
 if not aj and tk:o.append((a|q<<5,tk))
def G():
 b,w,k,s=P[:4];us=b if s==0 else w;tm=w if s==0 else b;oc=us|tm;o=[]
 for q in bits(us):H(q,q,(k>>q)&1,dr((k>>q)&1,s),oc&~(1<<q),tm,0,s,o)
 if o:return[*dict.fromkeys(o)]
 for q in bits(us):
  kg=(k>>q)&1
  for d in dr(kg,s):
   t=A[q*4+d]
   if t>=0 and not(oc>>t)&1:o.append((q|t<<5|(1 if not kg and cr(s,t)else 0)<<10,0))
 return o
def Fp(q,kg,ds,oc,tm,tk,ph,to,cp,s):
 for d in ds:
  ld=C[q*4+d]
  if ld<0 or(oc>>ld)&1:continue
  md=A[q*4+d]
  if not(tm>>md)&1 or not(cp>>md)&1 or(tk>>md)&1:continue
  t=tk|1<<md
  if t==cp and ld==to:return ph+[ld]
  if kg or not cr(s,ld):
   r=Fp(ld,kg,ds,oc&~(1<<md),tm&~(1<<md),t,ph+[ld],to,cp,s)
   if r:return r
 return None
def K(m,c):
 U.append((P[0],P[1],P[2],P[4]));a=m&31;t=m>>5&31
 if P[3]==0:P[0]=P[0]^(1<<a)|(1<<t);P[1]&=~c
 else:P[1]=P[1]^(1<<a)|(1<<t);P[0]&=~c
 kk=P[2]&~c
 if P[2]>>a&1:kk=kk^(1<<a)|(1<<t)
 elif m>>10:kk|=1<<t
 P[2]=kk;P[4]=0 if c else P[4]+1;P[3]^=1
def N():
 P[0],P[1],P[2],P[4]=U.pop();P[3]^=1
def V():
 b,w,k=P[:3];mt=ps=0
 for q in bits(b|w):
  if b>>q&1:
   if k>>q&1:mt+=160;ps+=F[q]
   else:mt+=100;ps+=E[q]
  elif k>>q&1:mt-=160;ps-=F[31-q]
  else:mt-=100;ps-=E[31-q]
 t=mt*(24-(b|w).bit_count());sc=mt+ps+(t//96 if t>=0 else-((-t)//96))
 return sc if P[3]==0 else-sc
def R(dp,a,bt,pl):
 global n,x
 n+=1
 if x or z and n>g:x=True;return 0
 if P[4]>=40:return 0
 ms=G()
 if not ms:return-100000+pl
 if dp<=0 and ms[0][1]==0:return V()
 ky=(P[0],P[1],P[2],P[3],P[4]);en=T.get(ky);tmv=-1
 if en is not None:
  tmv,td,ts,tf=en
  if td>=dp and(tf==0 or tf==1 and ts>=bt or tf==2 and ts<=a):return ts
 kk=P[2];sc=[]
 for m,c in ms:
  if m==tmv:s=1<<30
  elif c:s=(1<<29)+(c.bit_count()*4+(c&kk).bit_count())*2+(m>>10)
  else:s=0
  sc.append((-s,m,c))
 sc.sort();a0=a;bs=-100001;bm=sc[0][1]
 for _,m,c in sc:
  K(m,c);s=-R(dp-1,-bt,-a,pl+1);N()
  if x:return 0
  if s>bs:bs=s;bm=m
  if s>a:a=s
  if a>=bt:break
 fl=2 if bs<=a0 else 1 if bs>=bt else 0
 T[ky]=(bm,dp,bs,fl);return bs
def W(b,w,k,s,qt,pl):
 global n,g,x,z
 P[0],P[1],P[2],P[3],P[4]=b,w,k,s,qt;cd=[[m,c,0]for m,c in G()];bs=cd[0]
 if len(cd)>1:
  g=(13000+(24-(b|w).bit_count())*300)//(1+(pl>120)+(pl>220));T.clear()
  n=0;dp=1
  while dp<=64:
   x=False;z=dp>=2;a=-100001
   for c in cd:
    K(c[0],c[1]);c[2]=-R(dp-1,-100001,-a,1);N()
    if x:break
    if c[2]>a:a=c[2]
   if x:break
   cd.sort(key=lambda c:-c[2]);bs=cd[0]
   if bs[2]>=99872:break
   dp+=1
 m,c=bs[0],bs[1];a=m&31;t=m>>5&31
 if not c:return[a,t]
 us=b if s==0 else w;tm=w if s==0 else b;kg=(k>>a)&1
 return Fp(a,kg,dr(kg,s),(us|tm)&~(1<<a),tm,0,[a],t,c,s)
def O(q):return"abcdefgh"[((q&3)<<1)|(q>>2&1)]+str(q//4+1)
def Y(tx):
 sq,sd,qt=tx.split();b=w=k=0
 for i,ch in enumerate(sq):
  v=".bBwW".find(ch)
  if v>0:
   if v<3:b|=1<<i
   else:w|=1<<i
   if v%2==0:k|=1<<i
 return b,w,k,0 if sd=="b"else 1,int(qt)
def Z(pt,bd):
 with u.urlopen(u.Request(rl+pt,json.dumps(bd).encode(),{"content-type":"application/json"}))as rs:return json.load(rs)
rl=os.environ["MAKEFUN_ENV_URL"]
while True:
 gm=Z("/game",{})
 if gm["status"]=="done":break
 while gm["status"]=="your_move":
  gm=Z("/move",{"game":gm["game"],"move":"".join(O(s)for s in W(*Y(gm["position"]),gm["plies"]))})
