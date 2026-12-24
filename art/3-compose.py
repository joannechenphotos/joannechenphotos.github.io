import cv2, numpy as np
R=lambda k: cv2.imread(f'out/cut_{k}.png',cv2.IMREAD_UNCHANGED)
def trim(im):
    ys,xs=np.where(im[...,3]>8); return im[ys.min():ys.max()+1,xs.min():xs.max()+1]
def recolor(im,kind):
    lab=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2LAB).astype(np.float32); L,a,b=lab[...,0],lab[...,1]-128,lab[...,2]-128
    w=np.clip((a+1)/9,0,1)                       # petals and reflection, not leaves
    # Fade the change below the waterline so reflections keep Monet's violet, and
    # leave the reddest strokes partly red.
    yy=np.linspace(0,1,im.shape[0])[:,None]; w=w*(1-.62*np.clip((yy-.54)/.12,0,1)); w=w*(1-.45*np.clip((a-30)/18,0,1))
    if kind=='yellow':
        ch=np.clip(np.hypot(a,b)/45,0,1); a2=a*.12-3; b2=20+20*ch; L2=np.clip(L*.86+44,0,248)
    else:
        a2=a*.22+1; b2=b*.35+6; L2=np.clip(L*.80+58,0,250)
    for i,v in ((0,L2),(1,a2+128),(2,b2+128)): lab[...,i]=lab[...,i]*(1-w)+v*w
    o=im.copy(); o[...,:3]=cv2.cvtColor(np.clip(lab,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR); return o
def over(c,s,x,y):
    x,y=int(x),int(y); h,w=s.shape[:2]; r=c[y:y+h,x:x+w]; sa=s[...,3:]/255.; ra=r[...,3:]/255.; oa=sa+ra*(1-sa)
    r[...,:3]=np.where(oa>0,(s[...,:3]*sa+r[...,:3]*ra*(1-sa))/np.maximum(oa,1e-6),0); r[...,3:]=oa*255
def make(name,bl,pd,ps,bx,line,kind=None,bs=1.0,flip=False):
    b,p=trim(R(bl)),trim(R(pd))
    if bl=='C':                                  # drop a thin curl of paint under the leaf
        a=b[...,3].copy(); o=cv2.morphologyEx(a,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
        h,w=a.shape; reg=np.zeros_like(a); reg[int(h*.80):,int(w*.55):]=1; b=b.copy(); b[...,3]=np.where(reg>0,np.minimum(a,cv2.GaussianBlur(o,(0,0),2)),a)
    if kind: b=recolor(b,kind)
    if flip: b=b[:,::-1]
    p=cv2.resize(p,None,fx=ps,fy=ps,interpolation=cv2.INTER_AREA); b=cv2.resize(b,None,fx=bs,fy=bs,interpolation=cv2.INTER_AREA)
    c=np.zeros((1100,1200,4),np.uint8); px,py=250,500; over(c,p,px,py)
    over(c,b,px+p.shape[1]*bx-b.shape[1]/2, py+p.shape[0]*.80-b.shape[0]*line)
    c=trim(c); s=480/max(c.shape[:2]); c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'out/lily-{name}.png',c); return c
S={'pink-1':make('pink-1','A','P1',.62,.42,.62),'pink-2':make('pink-2','B','P4',.62,.58,.62),
   'coral-1':make('coral-1','C','P2',.55,.45,.66),'coral-2':make('coral-2','C','P6',.60,.60,.66,flip=True,bs=.92),
   'white-1':make('white-1','D','P5',.52,.52,.94,bs=.9),'white-2':make('white-2','B','P1',.60,.40,.62,'white',flip=True),
   'yellow-1':make('yellow-1','A','P3',.72,.55,.62,'yellow',flip=True),'yellow-2':make('yellow-2','B','P2',.55,.42,.62,'yellow')}
clean=cv2.imread('out/clean.png'); H,W=clean.shape[:2]
# Water mask: white where water may move, dark over the lily pads
m=np.full((H,W),255,np.uint8)
polys=[[(0,90),(650,90),(690,230),(690,380),(300,430),(200,470),(200,580),(0,580)],[(380,0),(1440,0),(1440,60),(950,115),(400,95)],[(1840,15),(2720,15),(2700,115),(2000,115)],[(2830,0),(3000,0),(3000,125),(2830,115)],
 [(950,150),(1500,120),(2100,140),(2510,300),(2300,380),(1700,410),(970,320)],[(2550,160),(3000,150),(3000,290),(2550,270)],[(1290,710),(1480,630),(2200,600),(2800,640),(3000,660),(3000,840),(2700,865),(1600,865)],
 [(1490,1080),(2000,1010),(2450,975),(2700,1030),(3000,1050),(3000,1375),(2050,1385),(1830,1300),(1490,1165)],[(2350,1560),(2490,1390),(2800,1365),(3000,1365),(3000,1815),(2870,1815),(2480,1745),(2350,1690)],
 [(0,1630),(340,1630),(390,1800),(540,1835),(700,1900),(910,1880),(920,2010),(700,2085),(575,2090),(570,2190),(610,2300),(440,2330),(450,2490),(230,2530),(220,2710),(0,2720)]]
for p in polys: cv2.fillPoly(m,[np.array(p)],0)
for x,y,a,b in [(860,2140,150,75),(1290,2070,135,62),(1600,2030,155,62),(2150,2060,118,48),(1060,2205,115,40),(1415,2205,105,44),(780,2295,145,64),(1060,2300,135,64),(1415,2300,115,64),(1640,2370,175,76),(2480,2360,205,76),(2790,2440,130,64),(1990,2552,52,34),(2275,2462,140,70),(1440,2600,165,76),(898,2512,130,64),(2172,2562,130,66),(572,2788,160,84),(2050,2182,135,64)]:
    cv2.ellipse(m,(x,y),(a,b),0,0,360,0,-1)
m=cv2.GaussianBlur(m,(0,0),13); cv2.imwrite('out/mask.png',cv2.resize(m,(750,round(750*H/W)),interpolation=cv2.INTER_AREA))
