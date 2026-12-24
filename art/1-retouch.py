import cv2, numpy as np, json, sys
PAD=140
src=cv2.imread('scan/monet.jpg'); H,W=src.shape[:2]
im=cv2.copyMakeBorder(src,PAD,PAD,PAD,PAD,cv2.BORDER_REFLECT_101)
# cx, cy, rx, ry in scan pixels
BIG=[(1254,2302,74,86),(1806,2198,68,92),(2275,2234,80,98),(288,2060,90,78),(30,1694,66,58),(14,2084,88,52)]
SMALL=[(1140,2162,30,32),(1402,2455,42,40),(1396,2506,24,19),(2116,2312,42,46),(2110,2354,26,18),(1972,2130,32,18),
 (40,536,44,38),(12,372,42,40),(155,345,38,34),(2945,748,58,44),(2216,66,36,28),(1512,306,26,24),(1716,336,36,26),(2788,215,34,30),(700,38,22,20),
 (1768,666,32,28),(1606,738,46,26),(1792,728,34,22),(2078,666,34,28),(2162,632,36,24),(2182,734,42,24),(2265,757,34,28),(2455,687,38,30),(2556,690,30,22),
 (1926,1118,34,34),(2026,1130,30,24),(2096,1166,34,26),(2162,1138,22,26),(2664,1222,38,32),(2800,1184,50,38),(2848,1257,30,24),(2952,1234,56,40),(2572,1236,40,42)]
spots=[(x+PAD,y+PAD,a,b) for x,y,a,b in BIG+SMALL]
allm=np.zeros(im.shape[:2],np.uint8)
for x,y,a,b in spots: cv2.ellipse(allm,(x,y),(a+4,b+4),0,0,360,255,-1)
out=im.copy()
lab=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),2),cv2.COLOR_BGR2LAB).astype(np.float32)
for i,(x,y,a,b) in enumerate(spots):
    m=18; x0,x1,y0,y1=x-a-m,x+a+m+1,y-b-m,y+b+m+1
    x0=max(x0,1);y0=max(y0,1);x1=min(x1,im.shape[1]-1);y1=min(y1,im.shape[0]-1)
    core=np.zeros((y1-y0,x1-x0),np.uint8); cv2.ellipse(core,(x-x0,y-y0),(a,b),0,0,360,255,-1)
    ring=((cv2.dilate(core,np.ones((31,31)))>0)&(core==0)&(allm[y0:y1,x0:x1]==0)).astype(np.float32)
    # Look mostly sideways: Monet's strokes and distance change up and down.
    rx,ry=(620,150) if i<6 else (330,60)
    sx0,sx1=max(PAD//2,x0-rx),min(im.shape[1]-PAD//2,x1+rx); sy0,sy1=max(PAD//2,y0-ry),min(im.shape[0]-PAD//2,y1+ry)
    win=lab[sy0:sy1,sx0:sx1]; tpl=lab[y0:y1,x0:x1]
    cost=cv2.matchTemplate(win,tpl,cv2.TM_SQDIFF,mask=cv2.merge([ring]*3))
    # A source may not contain any blossom.
    bad=cv2.matchTemplate((allm[sy0:sy1,sx0:sx1]>0).astype(np.float32),(core>0).astype(np.float32),cv2.TM_CCORR)
    cost[bad>0.5]=np.inf
    if not np.isfinite(cost).any(): print('no source',i); continue
    _,_,loc,_=cv2.minMaxLoc(np.where(np.isfinite(cost),cost,1e18))
    px,py=sx0+loc[0],sy0+loc[1]; patch=im[py:py+(y1-y0),px:px+(x1-x0)]
    out=cv2.seamlessClone(patch,out,core,((x0+x1)//2,(y0+y1)//2) if False else (x0+(np.where(core)[1].min()+np.where(core)[1].max()+1)//2, y0+(np.where(core)[0].min()+np.where(core)[0].max()+1)//2),cv2.NORMAL_CLONE)
res=out[PAD:PAD+H,PAD:PAD+W]
cv2.imwrite('out/clean.png',res)
