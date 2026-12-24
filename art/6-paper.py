"""Paints the watercolor paper behind the welcome text, and the brushstroke button."""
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
def sheet(W,H,name,q):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); edge=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy))
    torn=edge-(3+5*noise(H,W,10,oct=3)+7*noise(H,W,70,oct=3))                 # torn, feathery edge
    a=np.clip(torn/1.6+.5,0,1)
    # cold-press grain, lit from the top left
    g=cv2.GaussianBlur(noise(H,W,5,oct=2)*.7+noise(H,W,11,oct=2)*.6,(0,0),1.1); light=(np.roll(g,(2,2),(0,1))-g)*23
    col=np.full((H,W,3),(250,247,240),np.float32)+light[...,None]
    # a faint bloom of the pond's colors in two opposite corners
    k=min(W,H)*.62; d=np.minimum(np.hypot(xx,(yy-0)*1.1),np.hypot(W-xx,(H-yy)*1.1))/k
    for tint,al0,off in (((112,150,196),.26,0.),((150,138,196),.20,.12),((122,170,146),.17,.2)):
        n=noise(H,W,min(W,H)*.30,oct=4); m=sm(.62,.18,n*.5+(d+off)*.55)
        al=np.clip(m*(.5+.5*noise(H,W,60,oct=3))*(.88+.24*noise(H,W,3,oct=1))*al0,0,.4)[...,None]
        col=col*(1-al)+col*np.array(tint,np.float32)/255*al
    col-=(np.exp(-np.maximum(torn,0)/3.2)*16)[...,None]                         # soft shadow inside the torn edge
    cv2.imwrite(OUT+name,np.dstack([col[...,::-1],a*255]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
def stroke(W,H,name):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u,v=xx/W,yy/H
    bow=.5+.035*np.sin(u*5.2+.6); half=.40+.035*(noise(H,W,H*4,W*.16,2)-.5)*2
    body=half-np.abs(v-bow)
    hair=noise(H,W,3.2,W*.5,2); hair2=noise(H,W,7,W*.35,2)                       # bristle marks run along the stroke
    left=.035+.05*hair+.02*hair2; right=.90+.085*hair2-.10*(hair>.62)*hair
    a=np.clip(body*H/2.2,0,1)*sm(0,.012,u-left)*sm(0,.02,right-u)
    dry=sm(.70,.98,u)*sm(.45,.75,noise(H,W,2.6,W*.3,2)); a*=1-.85*dry            # paint runs out toward the end
    dens=.50+.30*noise(H,W,H*.9,W*.25,3)+.20*hair+.28*np.exp(-np.maximum(body,0)*H/5)
    light,dark=np.array((74,108,158),np.float32),np.array((30,50,98),np.float32); t=np.clip(dens,0,1)[...,None]
    cv2.imwrite(OUT+name,np.dstack([(light*(1-t)+dark*t)[...,::-1],a*255]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
sheet(1300,1130,'paper-wide.webp',80); sheet(860,1480,'paper-tall.webp',80); stroke(900,190,'stroke.webp')
