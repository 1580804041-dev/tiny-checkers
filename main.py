import os,json,gc
import urllib.request as U
from functools import lru_cache

R=range(32)
B=[1<<i for i in R]
N=[chr(97+(i-i//8*2)%8)+str(1+i%8) for i in R]
ids=sorted(R,key=lambda i:N[i][::-1])
P=b'&&*.149$0$&*/49$&&((+29$0&*,-07$',b'$941.*&&$70-,*&0$92+((&&$94/*&$0',b'BJRZZRJBGGDLSSLDEKKEEKKEDLSSLDGG'
D=[(1,0x5f777d7f,0xf333c3f),(9,0x3f6f7b7e,0x3f0f333c),
   (31,0xbeeefafe,0x3cccf0fc),(23,0xdef6fc7e,0xccf0fc3c)]
dirs=(D,D[2:]+D[:2])
ct=int.bit_count

@lru_cache(24576)
def gen(p,o,k,s,leaf=0,at=0):
 e=4294967295^(p|o)
 e|=e<<32
 foe=o|o<<32
 out=[]
 for cap in ((1,) if at else (1,0)):
  for n,(d,S,J) in enumerate(dirs[s]):
   z=(at or p)&(-1 if n<2 else k)
   ds=d*(1+cap)&31
   z&=J&(foe>>d) if cap else S
   z&=e>>ds
   if z and leaf and not cap:return 1
   while z:
    u=z&-z
    z-=u
    i=u.bit_length()-1
    t=B[j:=(i+ds)&31]
    v=cap*B[(i+d)&31]
    a,b=(p^u)|t,o^v
    king=k&u or (0x80808080,0x1010101)[s]&t
    g=k&~(u|v)|(t if king else 0)
    if cap and (k&u or not king) and (seq:=gen(a,b,g,s,0,t)):
     out.extend((N[i]+m,pos,1) for m,pos,_ in seq)
     continue
    out.append((N[i]+N[j],(b,a,g,s^1),cap))
  if out:break
 return out

TB={(a|b,c):0 for a in B for b in [0]+B if b<a for c in B if not (a|b)&c}
TB.update({(o,p):0 for p,o in TB})
L={z:[v[:2] for _,v,_ in gen(*z,z[0]|z[1],0)] for z in TB}
while (q:={z:2*(w>0)-1-w for z,cs in L.items()
  if (w:=min((TB.get(c,-99) for c in cs),default=100))}):
 TB.update(q)
 for z in q:del L[z]
del L

@lru_cache(32768)
def value(p,k,s):
 v=64*ct(p)
 for d,mask,_ in D[:2]:v+=3*ct(p&mask&((p|p<<32)>>d))
 while p:
  u=p&-p
  p-=u
  v+=P[2 if u&k else s][u.bit_length()-1]
 return v

def ev(p,o,k,s):
 a,b=ct(p),ct(o)
 return value(p,p&k,s)-value(o,o&k,s^1)+int((500*(a-b)+370*(ct(p&k)-ct(o&k)))/(2+a+b))+20

def parse(pos):
 posb,side,h=pos.split()
 s=side=='w'
 a,b,k=[sum(B[i] for i,c in zip(ids,posb) if c in g) for g in ('bB','wW','BW')]
 if s:a,b=b,a
 return (a,b,k,s),int(h)

tt={}
def choose(pos,ply=0,limit=68000):
 b,h=parse(pos)
 root=gen(*b)
 if h>=40 or ply>=400 or not root:return '',0
 bm=root[0][0]
 if len(root)<2:return bm,0
 n=0
 if len(tt)>60000:tt.clear()
 kill,hist={},{}
 def ab(b,h,t,d,lo,hi):
  nonlocal n,bm
  if n>=limit:raise StopIteration
  n+=1
  if h>=40:return 0
  if t!=ply and b[0]|b[1]==b[2] and (v:=TB.get(b[:2]))!=None:
   e=99-abs(v)
   if not v:return 0
   if e<40-h and e<=400-t:return (10000-t-e)*(2*(v>0)-1)
  dep,v,f,pv=tt.get(key:=(b,h,t),(-1,0,0,''))
  if dep>=d and (not f or f>0 and v>=hi or f<0 and v<=lo):return v
  ms=gen(*b,d==0 or t==400)
  if not ms:return t-10000
  if t==400:return 0
  if ms==1:return int(ev(*b)*min(16,40-h)/16)
  low,v,cut=lo,-11000,kill.get(t)
  if hi==lo+1 and not ms[0][2]:
   if 0<d<4 and ev(*b)-55*d>=hi:return hi
   if d>4 and ab(b,h,t,d-3,hi+24,hi+25)>=hi+25:return hi
  if len(ms)>1:ms=sorted(ms,key=lambda x:(x[0]==pv,x[0]==cut,hist.get(x[0],0),len(x[0])),reverse=True)
  for i,(m,c,cap) in enumerate(ms):
   nh=0 if cap else h+1
   nd=max(0,d-(not cap or len(ms)>1))
   red=(i>1 and d>=3 and not cap)*(1+(i>5 and d>6))
   w=-ab(c,nh,t+1,nd-red,-hi if not i else -lo-1,-lo)
   if i and w>lo and (red or w<hi):w=-ab(c,nh,t+1,nd,-hi,-lo)
   if w>v:
    v,pv=w,m
    if t==ply:bm=m
   if v>lo:lo=v
   if lo>=hi:
    if not cap:
     kill[t]=m
     hist[m]=hist.get(m,0)+d*d
    break
  tt[key]=d,v,(v>=hi)-(v<=low),pv
  return v
 try:
  for d in range(1,25):
   v=ab(b,h,ply,d,-11000,11000)
   bm=tt[b,h,ply][3]
   if abs(v)>9500:break
 except StopIteration:pass
 del ab
 return bm,n

def post(path,**data):
 r=U.Request(base+path,json.dumps(data).encode(),{'Content-Type':'application/json'})
 with U.urlopen(r) as f:return json.load(f)
if __name__=='__main__':
 gc.disable()
 base=os.environ['MAKEFUN_ENV_URL'].rstrip('/')+'/'
 while (g:=post('game'))['status']!='done':
  tt.clear()
  bank=1150000
  while g['status']=='your_move':
   m,n=choose(g['position'],g['plies'],min(68000,max(600,bank//18)))
   bank-=n
   L=g['legal_moves']
   n=g['game']
   g=post('move',game=n,move=m if m in L else min(L)) if L else post('resign',game=n)
