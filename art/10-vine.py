"""Grows the vine around the portrait from two stem drawings (Nos. 25 and 26 in
botanical-credits.md). Two shoots start at the bottom centre, climb the sides
and meet at the top. Pieces vary in kind, length, side and angle, so nothing
repeats evenly. The stem runs along the photo's edge; inner leaves lie over it."""
import cv2, numpy as np
rng=np.random.default_rng(26); K=3                       # drawn at triple size, then reduced
PW,PH,M=800,1000,150; W,H=PW+2*M,PH+2*M                  # photo, and room for leaves around it
SRC='scan/botanical/cutouts/'
def load(name,flip=False,tint=None):
    im=cv2.imread(SRC+name,cv2.IMREAD_UNCHANGED).astype(np.float32)
    if flip: im=im[:,::-1]
    if tint: im[...,:3]=np.clip(im[...,:3]*tint,0,255)
    return im
r26=load('26-pervenche-runner.png'); r25=load('25-grenadier-twig.png',flip=True,tint=(1.28,.97,.80))   # olive brought toward deep green
def part(im,left=0,right=0):
    """A length of a stem. Leaves cut by the crop fade out, so no straight cut shows."""
    im=im.copy(); w=im.shape[1]; x=np.arange(w,dtype=np.float32); ramp=np.ones(w,np.float32)
    if left: ramp*=np.clip(x/left,0,1)
    if right: ramp*=np.clip((w-1-x)/right,0,1)
    keep=np.abs(np.arange(im.shape[0])[:,None]-STEM)<14      # but the stem itself stays whole
    im[...,3]*=np.where(keep,1,ramp[None,:]); return im
# name: image, where its stem starts and ends (the tip is at the end)
STEM=326; runner=part(r26[:,:1200],right=70); STEM=352; tip=part(r26[:,1050:],left=70); STEM=305; half=part(r25[:,:760],right=80); end=part(r25[:,640:],left=80)
PIECES={'runner':(runner,(0,300),(1200,352)),'runner-tip':(tip,(0,352),(733,352)),
        'twig':(r25,(0,310),(1260,300)),'twig-half':(half,(0,310),(760,305)),'twig-end':(end,(0,304),(620,300))}
canvas=np.zeros((H*K,W*K,4),np.float32)                  # premultiplied
def place(name,A,B,mirror):
    im,p0,p1=PIECES[name]; p0,p1,A,B=[np.array(v,np.float32) for v in (p0,p1,A,B)]
    perp=lambda v: np.array((-v[1],v[0]),np.float32)
    src=np.float32([p0,p1,p0+perp(p1-p0)]); dst=np.float32([A,B,A+perp(B-A)*(-1 if mirror else 1)])*K
    pm=im.copy(); pm[...,:3]*=pm[...,3:]/255.
    w=cv2.warpAffine(pm,cv2.getAffineTransform(src,dst),(W*K,H*K),flags=cv2.INTER_AREA)
    a=w[...,3:]/255.; canvas[:]=w+canvas*(1-a)
def shoot(side):
    """One shoot: along the bottom from the centre, up one side, along the top to the centre.
    Each piece stays on one edge, so the vine turns squarely at the corners."""
    sx=lambda x: x if side<0 else W-x
    pts=np.float32([(sx(M+PW/2),M+PH),(sx(M),M+PH),(sx(M),M),(sx(M+PW/2+20),M)]); last=None
    for i in range(3):
        P,Q=pts[i],pts[i+1]; run=np.linalg.norm(Q-P); d=(Q-P)/run; n=np.array((-d[1],d[0])); s=-25. if i==0 else 0.
        stop=run-(150 if i==2 else 0)                    # the top leaves room for the tips to meet
        while s<stop-40:
            name=rng.choice([k for k in ('runner','twig','twig-half','twig-end','runner') if k!=last]); last=name
            length={'runner':rng.uniform(300,400),'twig':rng.uniform(300,380),'twig-half':rng.uniform(170,230),'twig-end':rng.uniform(150,200)}[name]
            if stop-(s+length)<90: length=stop-s          # finish exactly at the corner, never round it
            A,B=P+d*max(s,0),P+d*(s+length)
            place(name,A+n*rng.uniform(-4,4),B+n*rng.uniform(-4,4),rng.random()<.5)
            s+=length*(rng.uniform(.62,.86) if s+length<stop-1 else 1)
    place('runner-tip',pts[2]+d*(run-170),pts[2]+d*(run-170+rng.uniform(190,230)),side>0)   # the tip curls where the shoots meet
# The stem itself, so the photo's edge is covered all the way round
line=np.zeros((H*K,W*K),np.uint8); t=np.linspace(0,2*np.pi,900)
ring=[]; R=5
for cx,cy,a0 in ((M+PW-R,M+R,-90),(M+PW-R,M+PH-R,0),(M+R,M+PH-R,90),(M+R,M+R,180)):
    ring+= [(cx+R*np.cos(np.radians(a)),cy+R*np.sin(np.radians(a))) for a in np.linspace(a0,a0+90,12)]
ring=np.array(ring+ring[:1],np.float32); wob=rng.normal(0,1.2,ring.shape).astype(np.float32); ring+=cv2.GaussianBlur(wob,(1,7),2)
for col,th in (((40,58,46),13),((118,160,138),8)):
    layer=np.zeros((H*K,W*K,4),np.float32); cv2.polylines(layer,[np.round(ring*K).astype(np.int32)],False,(*col,255),th,cv2.LINE_AA)
    layer[...,:3]*=layer[...,3:]/255.; canvas[:]=layer+canvas*(1-layer[...,3:]/255.)
shoot(-1); shoot(1)
out=canvas.copy(); out[...,:3]=np.where(out[...,3:]>0,out[...,:3]/np.maximum(out[...,3:],1e-3)*255,0)
out=cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
cv2.imwrite('../src/assets/fine-art/vine-border.webp',out,[cv2.IMWRITE_WEBP_QUALITY,88])
print('photo sits at: left %.2f%% top %.2f%% width %.2f%% height %.2f%%'%(100*M/W,100*M/H,100*PW/W,100*PH/H))
