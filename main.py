import json,os,random
from urllib.request import*
E=os.environ["MAKEFUN_ENV_URL"]
NB=[]
for i in range(32):
 r,f=i>>2,(i&3)*2+(i>>2&1);t=[]
 for e in(1,-1):
  for d in(-1,1):
   a,c=r+e,f+d
   t.append(a*4+(c-(a&1))//2 if 8>a>-1 and 8>c>-1 else -1)
 NB+=t,
DD={1:(0,1),-1:(2,3),2:(0,1,2,3),-2:(0,1,2,3)}
G=random.Random(712367).getrandbits
Z=[[G(64)for _ in range(32)]for _ in range(5)]
ZS=G(64)
H=ND=BUD=RP=0;TT={};HS={}
class AB(Exception):0
M=10**7
A=[0,4,8,13,19,26,34,0];C=[-3,0,2,4,4,2,0,-3];KR=[-2,1,3,4,4,3,1,-2];KF=[-2,0,2,3,3,2,0,-2]
def cap(b,s,p,sd,pa,cp,o):
 fd=0
 for d in DD[p]:
  m=NB[s][d]
  if m<0:continue
  l=NB[m][d];q=b[m]
  if l>=0 and q*sd<0 and not b[l]:
   fd=1;b[m]=0;b[s]=0;b[l]=p
   if p==1 and l>27 or p==-1 and l<4:o.append((pa+[l],cp+[(m,q)]))
   else:cap(b,l,p,sd,pa+[l],cp+[(m,q)],o)
   b[m]=q;b[s]=p;b[l]=0
 if not fd and len(pa)>1:o.append((pa,cp))
def gen(b,sd,co=0):
 o=[];w=[s for s in range(32)if b[s]*sd>0]
 for s in w:cap(b,s,b[s],sd,[s],[],o)
 if o or co==1:return o
 for s in w:
  for d in DD[b[s]]:
   t=NB[s][d]
   if t>=0 and not b[t]:
    o.append(([s,t],()))
    if co:return o
 return o
def do(b,mv):
 global H
 pa,cp=mv;p=b[pa[0]];H^=Z[p+2][pa[0]];b[pa[0]]=0
 for s,q in cp:H^=Z[q+2][s];b[s]=0
 e=pa[-1];np=p+(p==1 and e>27)-(p==-1 and e<4)
 b[e]=np;H^=Z[np+2][e]^ZS
 return p
def un(b,mv,p):
 global H
 pa,cp=mv;e=pa[-1];H^=Z[b[e]+2][e]^ZS;b[e]=0;b[pa[0]]=p;H^=Z[p+2][pa[0]]
 for s,q in cp:b[s]=q;H^=Z[q+2][s]
def ev(b):
 bm=bk=wm=wk=s=bb=wb=0
 for i in range(32):
  p=b[i];r=i>>2;f=(i&3)*2+(r&1)
  if p==1:bm+=1;s+=A[r]+C[f];bb+=i<4
  elif p==-1:wm+=1;s-=A[7-r]+C[f];wb+=i>27
  elif p==2:bk+=1;s+=KR[r]+KF[f]
  elif p==-2:wk+=1;s-=KR[r]+KF[f]
 n=bm+bk+wm+wk;KV=175+(24-n)*3
 mat=100*(bm-wm)+KV*(bk-wk);return mat+s+mat*(24-n)//24+6*(bb*(wm>4)-wb*(bm>4))
def order(mvs,tm):
 mvs.sort(key=lambda mv:(1<<30)if mv==tm else(1<<22)+sum(200 if q*q==4 else 100 for _,q in mv[1])if mv[1]else HS.get((mv[0][0],mv[0][-1]),0),reverse=True)
 return mvs
def qs(b,sd,nc,ply,a,be):
 global ND
 if nc>=40:return 0
 mvs=gen(b,sd,1)
 if not mvs:
  return ev(b)*sd if gen(b,sd,2)else-M+ply
 ND+=1;bs=-M
 for mv in order(mvs,None):
  p=do(b,mv);v=-qs(b,-sd,0,ply+1,-be,-a);un(b,mv,p)
  if v>bs:bs=v
  if v>a:a=v
  if a>=be:break
 return bs
def se(b,sd,d,nc,ply,a,be):
 global ND
 if nc>=40 or RP+ply>=400:return 0
 if d<=0:return qs(b,sd,nc,ply,a,be)
 ND+=1
 if ND>BUD:raise AB
 a0,be0=a,be;e=TT.get(H);tm=e and e[3]
 if e:
  if e[0]>=d:
   if e[2]==0:return e[1]
   if e[2]==1:a=max(a,e[1])
   else:be=min(be,e[1])
   if a>=be:return e[1]
 mvs=gen(b,sd)
 if not mvs:return-M+ply
 bs=-M;bm=None
 for mv in order(mvs,tm):
  p=do(b,mv);v=-se(b,-sd,d-1,0 if mv[1]else nc+1,ply+1,-be,-a);un(b,mv,p)
  if v>bs:bs=v;bm=mv
  if v>a:a=v
  if a>=be:
   if not mv[1]:
    kk=(mv[0][0],mv[0][-1]);HS[kk]=HS.get(kk,0)+d*d
   break
 TT[H]=(d,bs,2 if bs<=a0 else 1 if bs>=be0 else 0,bm)
 return bs
def choose(g):
 global H,ND,BUD,RP
 f=g["position"].split()
 b=[{'.':0,'b':1,'B':2,'w':-1,'W':-2}[ch]for ch in f[0]]
 sd=[-1,1][f[1]=='b'];nc=int(f[2]);RP=g["plies"]
 mvs=gen(b,sd)
 if len(mvs)<2:return g["legal_moves"][0]
 H=0
 for i,p in enumerate(b):H^=Z[p+2][i]if p else 0
 if sd<0:H^=ZS
 n=32-b.count(0)
 BUD=(8600+(24-n)*360)//(1+(RP>90)+(RP>180))
 TT.clear();HS.clear()
 best=mvs[0];od=mvs;ND=0
 for d in range(1,30):
  try:
   a=-M;res=[]
   for mv in od:
    p=do(b,mv);v=-se(b,-sd,d-1,0 if mv[1]else nc+1,1,-M,-a);un(b,mv,p)
    res.append((-v,mv));a=max(a,v)
  except AB:break
  res.sort(key=lambda x:x[0])
  od=[mv for _,mv in res];best=od[0]
 return"".join("abcdefgh"[(i&3)*2+(i>>2&1)]+str(i//4+1)for i in best[0])
def post(pth,body):
 rq=Request(E+pth,json.dumps(body).encode(),{"content-type":"application/json"})
 try:
  with urlopen(rq)as x:return json.load(x)
 except:return None
def main():
 while 1:
  g=post("/game",{})
  if not g or g["status"]=="done":break
  i=g["game"]
  while g["status"]=="your_move":
   g2=post("/move",{"game":i,"move":choose(g)})or post("/move",{"game":i,"move":g["legal_moves"][0]})
   if g2 is None:break
   g=g2
main()
