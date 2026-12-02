import gc,json,os
import urllib.request as U
from functools import lru_cache

R=range(32)
B=[2**i for i in R]
N=[chr((i-i//8*2)%8+97)+str(i%8+1) for i in R]
ids=sorted(R,key=lambda i:N[i][1::-1])
P=b'&&*.149$0$&*/49$&&((+29$0&*,-07$',b'$941.*&&$70-,*&0$92+((&&$94/*&$0',b'BJRZZRJBGGDLSSLDEKKEEKKEDLSSLDGG'
D=[(1,0x5f777d7f,0xf333c3f),(9,0x3f6f7b7e,0x3f0f333c),
   (31,0xbeeefafe,0x3cccf0fc),(23,0xdef6fc7e,0xccf0fc3c)]
dirs=(D,D[2:]+D[:2])
ct=int.bit_count

@lru_cache(3*8192)
def gen(p,o,k,s,leaf=0,at=0):
 e=(p|o)^0xFFFFFFFF
 e=e|e<<32
 foe=o<<32|o
 out=[]
 for cap in (1,) if at else (1,0):
  for n,(d,S,J) in enumerate(dirs[s]):
   z=(at or p)&(k if n>1 else -1)
   ds=(1+cap)*d&31
   z&=(foe>>d)&J if cap else S
   z&=e>>ds
   if leaf and z and cap==0:return 1
   while z:
    u=-z&z
    z=z-u
    i=-1+u.bit_length()
    t=B[j:=(ds+i)&31]
    v=B[(d+i)&31]*cap
    a,b=t|u^p,v^o
    king=(2155905152,16843009)[s]&t or u&k
    g=(t if king else 0)|k&~(v|u)
    if (not king or u&k) and cap and (seq:=gen(a,b,g,s,0,t)):
     out+=[(N[i]+m,pos,1) for m,pos,_ in seq]
     continue
    out.append((N[i]+N[j],(b,a,g,1-s),cap))
  if out:break
 return out

TB={(b|a,c):0 for a in B for b in [0]+B if a>b for c in B if not c&(b|a)}
TB.update({(p,o):0 for o,p in TB})
L={z:[v[:2] for _,v,_ in gen(*z,z[1]|z[0],0)] for z in TB}
while (q:={z:2*(w>0)-w-1 for z,cs in L.items()
  if (w:=min([TB.get(c,-99) for c in cs],default=100))}):
 TB.update(q)
 for z in q:del L[z]
del L

@lru_cache(2**15)
def value(p,k,s):
 v=ct(p)*64
 for d,mask,_ in D[:2]:v+=ct(((p<<32|p)>>d)&mask&p)*3
 while p:
  u=-p&p
  p=p-u
  v+=P[2 if k&u else s][-1+u.bit_length()]
 return v

def ev(p,o,k,s):
 b,a=ct(o),ct(p)
 return int(((a-b)*500+(ct(k&p)-ct(k&o))*370)/(b+a+2))+value(p,k&p,s)-value(o,k&o,1-s)+20

def parse(pos):
 posb,side,h=pos.split()
 s='w'==side
 a,b,k=[sum(B[i] for c,i in zip(posb,ids) if c in g) for g in ('bB','wW','BW')]
 if s:b,a=a,b
 return (a,b,k,s),int(h)

tt={}
def choose(pos,ply=0,limit=68000):
 b,h=parse(pos)
 root=gen(*b)
 if not root or ply>=400 or h>=40:return '',0
 bm=root[0][0]
 if 2>len(root):return bm,0
 n=0
 if 60000<len(tt):tt.clear()
 hist,kill={},{}
 def ab(b,h,t,d,lo,hi):
  nonlocal n,bm
  if limit<=n:raise StopIteration
  n=n+1
  if 40<=h:return 0
  if b[1]|b[0]==b[2] and t!=ply and None!=(v:=TB.get(b[:2])):
   e=-abs(v)+99
   if v==0:return 0
   if 40-h>e and 400-t>=e:return (2*(v>0)-1)*(10000-t-e)
  dep,v,f,pv=tt.get(key:=(b,h,t),(0-1,0,0,''))
  if d<=dep and (not f or hi<=v and f>0 or lo>=v and f<0):return v
  ms=gen(*b,0==d or t==400)
  if ms==[]:return t-10000
  if 400==t:return 0
  if 1==ms:return int(min(16,-h+40)*ev(*b)/16)
  cut,v,low=kill.get(t),-11000,lo
  if lo+1==hi and ms[0][2]==0:
   if 0<d<4 and hi<=ev(*b)-d*55:return hi
   if 4<d and hi+25<=ab(b,h,t,d-3,24+hi,hi+25):return hi
  if 1<len(ms):ms=sorted(ms,key=lambda x:(pv==x[0],cut==x[0],hist.get(x[0],0),len(x[0])),reverse=True)
  for i,(m,c,cap) in enumerate(ms):
   nh=0 if cap else 1+h
   nd=max(d-(1<len(ms) or not cap),0)
   red=(1+(d>6 and i>5))*(not cap and d>=3 and i>1)
   w=-ab(c,nh,1+t,nd-red,-lo-1 if i else -hi,-lo)
   if w>lo and i and (w<hi or red):w=-ab(c,nh,1+t,nd,-hi,-lo)
   if v<w:
    pv,v=m,w
    if ply==t:bm=m
   if lo<v:lo=v
   if hi<=lo:
    if cap==0:
     kill[t]=m
     hist[m]=d*d+hist.get(m,0)
    break
  tt[key]=d,v,(hi<=v)-(low>=v),pv
  return v
 try:
  for d in range(1,25):
   v=ab(b,h,ply,d,0-11000,11000)
   bm=tt[b,h,ply][-1]
   if 9500<abs(v):break
 except StopIteration:pass
 del ab
 return bm,n

def post(path,**data):
 r=U.Request(base+path,json.dumps(data).encode(),{'Content-Type':'application/json'})
 with U.urlopen(r) as f:return json.load(f)
if '__main__'==__name__:
 gc.disable()
 base=os.environ['MAKEFUN_ENV_URL'].rstrip('/')+'/'
 while 'done'!=(g:=post('game'))['status']:
  tt.clear()
  bank=115*10000
  while 'your_move'==g['status']:
   m,n=choose(g['position'],g['plies'],min(max(bank//18,600),68000))
   bank=bank-n
   L=g['legal_moves']
   n=g['game']
   g=post('move',move=m if m in L else min(L),game=n) if L else post('resign',game=n)
