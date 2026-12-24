import cv2, numpy as np
src=cv2.imread('scan/monet.jpg'); clean=cv2.imread('out/clean.png')
S=3
def up(a,interp=cv2.INTER_LANCZOS4): return cv2.resize(a,None,fx=S,fy=S,interpolation=interp)
def keep_big(m,frac=.04):
    n,l,st,_=cv2.connectedComponentsWithStats((m>0).astype(np.uint8)); 
    if n<2: return m
    big=st[1:,4].max(); ok=[i for i in range(1,n) if st[i,4]>frac*big]
    return np.isin(l,ok).astype(np.uint8)*255
def finish(img,mask,sharp=.5):
    a=cv2.GaussianBlur(up(mask.astype(np.float32),cv2.INTER_CUBIC),(0,0),2.2); a=np.clip((a/255-.38)/.34,0,1)
    b=up(img).astype(np.float32); b=np.clip(b+sharp*(b-cv2.GaussianBlur(b,(0,0),3)),0,255)
    return np.dstack([b,a*255]).astype(np.uint8)
def blossom(x0,y0,x1,y1,el,thr=17,grow=1):
    s,c=src[y0:y1,x0:x1],clean[y0:y1,x0:x1]
    ls,lc=[cv2.cvtColor(cv2.bilateralFilter(v,7,22,5),cv2.COLOR_BGR2LAB).astype(np.float32) for v in (s,c)]
    L,A,Bb=ls[...,0]*100/255,ls[...,1]-128,ls[...,2]-128
    e=np.zeros(L.shape,np.uint8); cv2.ellipse(e,(el[0]-x0,el[1]-y0),(el[2],el[3]),0,0,360,255,-1)
    petal=(A>7)|((L>66)&(A>-4)&(Bb>-7)); leaf=(L<43)&(A<-9)&(Bb>-6)
    if thr is None: k=petal
    else: k=petal|leaf
    d=np.linalg.norm(ls-lc,axis=2)
    if thr is not None: k&=d>thr
    m=(k&(e>0)).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    m=keep_big(m,.12)
    inv=cv2.bitwise_not(m); n,l,st,_=cv2.connectedComponentsWithStats(inv)   # fill holes
    for i in range(1,n):
        if st[i,4]<250: m[l==i]=255
    return finish(s,m)
def pad(x0,y0,x1,y1,el):
    s=clean[y0:y1,x0:x1]; m=np.full(s.shape[:2],cv2.GC_BGD,np.uint8)
    cx,cy,a,b=el[0]-x0,el[1]-y0,el[2],el[3]
    cv2.ellipse(m,(cx,cy),(a,b),0,0,360,cv2.GC_PR_FGD,-1); cv2.ellipse(m,(cx,cy),(int(a*.6),int(b*.5)),0,0,360,cv2.GC_FGD,-1)
    cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    k=np.isin(m,(1,3)).astype(np.uint8)*255; k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,9))); k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5)))
    return finish(s,keep_big(k,.5))
B={'A':blossom(1170,2205,1340,2400,(1258,2310,54,70),22),'B':blossom(1725,2095,1885,2300,(1808,2200,54,84),22),
   'C':blossom(2185,2125,2365,2340,(2276,2234,66,90),24),'D':blossom(190,1970,390,2150,(290,2056,84,72),None)}
P={'P1':pad(2130,2385,2440,2545,(2275,2462,135,62)),'P2':pad(1280,2520,1620,2690,(1440,2600,145,64)),'P3':pad(760,2430,1040,2590,(898,2512,118,56)),
   'P4':pad(2040,2495,2330,2640,(2172,2562,120,56)),'P5':pad(405,2695,750,2880,(572,2788,152,74)),'P6':pad(1915,2100,2225,2250,(2050,2182,130,56))}
for d in (B,P):
    for k,v in d.items(): cv2.imwrite(f'out/cut_{k}.png',v)
