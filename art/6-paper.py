"""Paints the dark watercolor paper behind the welcome text."""
import cv2, numpy as np
rng=np.random.default_rng(1874)
def noise(h,w,sy,sx=None,oct=3):
    sx=sx or sy; o=np.zeros((h,w),np.float32); amp=1.
    for k in range(oct):
        a,b=max(1.5,sy/2**k),max(1.5,sx/2**k); g=rng.random((int(h/a)+3,int(w/b)+3)).astype(np.float32)
        o+=amp*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); amp*=.5
    return (o-o.min())/(np.ptp(o)+1e-6)
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
OUT='../src/assets/fine-art/'
# A deep teal between the pond's blues and the plants' greens: the wash, a lighter bloom, and the pale core that shows where the paper is torn
WASH,BLOOM,CORE=[np.array(c,np.float32) for c in ((23,66,80),(44,100,114),(150,182,188))]
def sheet(W,H,name,q):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); edge=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy))
    torn=edge-(3+5*noise(H,W,10,oct=3)+7*noise(H,W,70,oct=3))                 # torn, feathery edge
    a=np.clip(torn/1.6+.5,0,1)
    # cold-press grain, lit from the top left
    g=cv2.GaussianBlur(noise(H,W,5,oct=2)*.7+noise(H,W,11,oct=2)*.6,(0,0),1.1); light=(np.roll(g,(2,2),(0,1))-g)*24
    # the wash pools darker in places, and its pigment settles into the hollows of the grain
    pool=noise(H,W,min(W,H)*.42,oct=4); col=WASH*(1.10-.24*pool-.16*(g.max()-g))[...,None]
    # a faint lighter bloom in two opposite corners
    k=min(W,H)*.62; d=np.minimum(np.hypot(xx,yy*1.1),np.hypot(W-xx,(H-yy)*1.1))/k
    m=sm(.62,.18,noise(H,W,min(W,H)*.30,oct=4)*.5+d*.55)*(.55+.45*noise(H,W,60,oct=3))*.55
    col=col*(1-m[...,None])+BLOOM*m[...,None]+light[...,None]
    rim=(np.exp(-np.maximum(torn,0)/2.4)*(.45+.55*noise(H,W,14,oct=2)))[...,None]  # bare fibres along the tear
    col=col*(1-rim)+CORE*rim
    cv2.imwrite(OUT+name,np.dstack([col[...,::-1],a*255]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
sheet(1300,1130,'paper-wide.webp',80); sheet(860,1480,'paper-tall.webp',80)
