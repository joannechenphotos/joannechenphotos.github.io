"""Paints the two watercolor ribbons. Original artwork, drawn entirely in code."""
import cv2, numpy as np
SS=2                                             # drawn at double size, then reduced
rng=np.random.default_rng(1906)
CALM=1.                                          # below 1 softens the watercolor patches
WOB,ROUND=3.2,4.2                                # edge wobble and corner rounding; lower is straighter
def noise(h,w,scale,oct=3):
    o=np.zeros((h,w),np.float32); amp=1
    for k in range(oct):
        s=max(2,scale/2**k); g=rng.random((int(h/s)+3,int(w/s)+3)).astype(np.float32)
        o+=amp*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); amp*=.5
    return (o-o.min())/(np.ptp(o)+1e-6)
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def curve(keys,x):                               # smooth curve through (x, y) points
    k=np.array(keys,float); xs,ys=k[:,0],k[:,1]; d=np.gradient(ys,xs); i=np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2)
    h=xs[i+1]-xs[i]; t=(x-xs[i])/h
    return (2*t**3-3*t**2+1)*ys[i]+(t**3-2*t**2+t)*h*d[i]+(-2*t**3+3*t**2)*ys[i+1]+(t**3-t**2)*h*d[i+1]
class Sheet:
    def __init__(s,W,H): s.W,s.H=W*SS,H*SS; s.rgb=np.zeros((s.H,s.W,3),np.float32); s.a=np.zeros((s.H,s.W),np.float32)
    def lay(s,poly,shade=0.,grad=None):
        m=np.zeros((s.H,s.W),np.uint8); cv2.fillPoly(m,[np.round(np.array(poly)*SS*16).astype(np.int32)],255,cv2.LINE_AA,4)
        # a hand-cut edge, not a ruler-straight one
        yy,xx=np.mgrid[0:s.H,0:s.W].astype(np.float32); wob=WOB*SS
        m=cv2.remap(m,xx+(noise(s.H,s.W,46*SS,2)-.5)*wob,yy+(noise(s.H,s.W,46*SS,2)-.5)*wob,cv2.INTER_LINEAR)
        b=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),ROUND*SS); m=(sm(.40,.60,b)*255).astype(np.uint8)   # soften corners
        m=np.clip((cv2.GaussianBlur(b,(0,0),.6*SS)-.5)*9*SS/2+.5,0,1); m=(m*255).astype(np.uint8)
        dist=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)/SS
        wash=sm(.42,.66,noise(s.H,s.W,120*SS,3)); n=noise(s.H,s.W,210*SS,3); pool=sm(.50,.535,n)
        rim=np.exp(-((n-.518)/.010)**2)          # pigment gathers where a wash dried
        d=.09+(1-CALM)*.13+CALM*(.20*wash+.11*pool+.05*rim)+.20*np.exp(-dist/7)+.34*np.exp(-dist/1.5)*(.35+.9*noise(s.H,s.W,60*SS,2))+shade
        if grad is not None: d=d+grad(xx/SS,yy/SS)
        d=d*(.86+.28*noise(s.H,s.W,3.2*SS,2))+(noise(s.H,s.W,2.2*SS,1)-.5)*.045
        d=np.clip(d,0,1)[...,None]
        light,mid,dark=[np.array(c,np.float32) for c in ((250,246,238),(204,193,174),(122,108,88))]
        col=np.where(d<.5,light+(mid-light)*d*2,mid+(dark-mid)*(d-.5)*2)
        a=(m/255.).astype(np.float32); A=a[...,None]; s.rgb=col*A+s.rgb*(1-A); s.a=a+s.a*(1-a)
    def save(s,path,w):
        im=np.dstack([s.rgb[...,::-1],s.a*255]).clip(0,255).astype(np.uint8); im=cv2.resize(im,(w,round(w*s.H/s.W)),interpolation=cv2.INTER_AREA)
        cv2.imwrite(path,im); return im
def band(W,x0,x1,y0,th,sag,lean=7,n=60):
    u=np.linspace(-1,1,n); c,h=(x0+x1)/2,(x1-x0)/2
    top=[(c+v*(h-lean),y0+sag*(1-v*v)) for v in u]; bot=[(c+v*(h+lean),y0+th+sag*(1-v*v)) for v in u[::-1]]
    return top+bot
def tail(sheet,mid,thick,notch,side,W,shade):
    x=np.linspace(mid[0][0],mid[-1][0],160); c,t=curve(mid,x),curve(thick,x)
    top=list(zip(x,c-t/2)); bot=list(zip(x,c+t/2))[::-1]; poly=top+bot+[notch]
    slope=np.gradient(c,x)
    f=lambda xx,yy: np.interp(W-xx if side else xx,x,shade(x,slope)).astype(np.float32)
    if side: poly=[(W-a,b) for a,b in poly]
    sheet.lay(poly,0,f)
def ribbon(W,H,x0,x1,y0,th,sag,mid,thick,notch,fold,out,width):
    s=Sheet(W,H)
    for side in (0,1):
        # falling stretches sit in shade; darkest just behind the front band
        tail(s,mid,thick,notch,side,W,lambda x,sl: .20*sm(-.1,.9,-sl)+.05*sm(0,.8,sl)+.34*sm(x0-46,x0+4,x))
        tri=[(x0-7,y0+th),(x0+fold,y0+th+sag*(1-(1-fold/((x1-x0)/2))**2)),(x0+fold,curve(mid,np.array([x0+fold]))[0]+curve(thick,np.array([x0+fold]))[0]/2)]
        s.lay([(W-a,b) for a,b in tri] if side else tri,.52)
    s.lay(band(W,x0,x1,y0,th,sag),-.03,lambda xx,yy: .10*np.exp(-(xx-x0)/26)+.10*np.exp(-(x1-xx)/26))
    return s.save(out,width)
# Phones. This random state repeats the exact watercolor that was approved.
# The negative sag arches it upward, to match the ribbon for computers.
rng.bit_generator.state={'bit_generator':'PCG64','state':{'state': 123296894156406895132868141559615306109, 'inc': 107380763063501882780682104722903054727},'has_uint32':0,'uinteger':0}
comp=ribbon(900,280,112,788,58,140,-40,
  mid=[(16,212),(60,200),(120,192),(180,194)],thick=[(16,104),(60,112),(120,120),(180,124)],notch=(52,208),fold=58,out='out/ribbon-compact.png',width=1100)

# Computers: an arched ribbon that folds back twice on each side. The folded
# pieces bend a little, the way cloth does when it turns over.
def arc(p,q,dx=0.,dy=0.,n=16):
    """Points from p to q, pushed sideways (dx) or down (dy) most in the middle."""
    t=np.linspace(0,1,n)[:-1]; k=4*t*(1-t)
    return list(zip(p[0]+(q[0]-p[0])*t+dx*k, p[1]+(q[1]-p[1])*t+dy*k))
rng=np.random.default_rng(1899); CALM=.62; WOB,ROUND=1.3,2.0
W,H=1700,560
s=Sheet(W,H)
X0,X1,Y0,TH,RISE=268,1432,136,182,100
SLOPE=.25                                        # how steeply the folded pieces run
M1=(168,204); M4=(189,360)                       # the middle piece's outer edge, parallel to the front's end
mid_y=lambda x,p: p[1]+(x-p[0])*SLOPE            # its top (from M1) and bottom (from M4) edges
TIP,TW,TS=22,172,.12                             # the loose end: where it stops, its width, its slope
tail_y=lambda x,top: 268+(0 if top else TW)+(x-TIP)*TS
FA,FB=267,372                                    # where each fold turns under
SAG,LIFT=9,-8                                    # the loose end sags, the middle piece arches
for side in (0,1):
    m=(lambda pts: [(W-a,b) for a,b in pts]) if side else (lambda pts: pts)
    X=(lambda xx: W-xx) if side else (lambda xx: xx)
    # 1. the loose end, with its notch; the tip lifts a little
    t1,t2=(TIP,tail_y(TIP,1)-7),(TIP,tail_y(TIP,0)-7); notch=(TIP+66,tail_y(TIP+66,1)+TW/2-3)
    s.lay(m(arc((FA,tail_y(FA,1)),t1,dy=SAG)+arc(t1,notch,dy=3)+arc(notch,t2,dy=-3)+arc(t2,(FA,tail_y(FA,0)),dy=SAG)+[(FA,tail_y(FA,0))]),0,
          lambda xx,yy: .40*sm(150,FA,X(xx))+.07*np.exp(-((X(xx)-95)/38)**2))
    # 2. the shaded underside where it turns under the middle piece
    s.lay(m([(M4[0]-3,M4[1]-5),(FA,mid_y(FA,M4)-14)]+arc((FA,tail_y(FA,0)),(M4[0]-3,M4[1]-5),dx=-5,dy=4)),.50)
    # 3. the middle piece, a step behind the front
    s.lay(m(arc(M1,(340,mid_y(340,M1)),dy=LIFT)+arc((340,mid_y(340,M1)),(FB,mid_y(FB,M4)))+arc((FB,mid_y(FB,M4)),M4,dy=LIFT)+arc(M4,M1,dx=-4)),.04,
          lambda xx,yy: .34*sm(236,300,X(xx))+.06*np.exp(-((X(xx)-215)/26)**2))
    # 4. the shaded underside where that turns under the front
    s.lay(m([(X0+20,Y0+TH-8),(FB,Y0+TH-34)]+arc((FB,mid_y(FB,M4)),(X0+20,Y0+TH-8),dx=-5,dy=4)),.50)
# 5. the front, arched like a bridge
u=np.linspace(-1,1,80); c=(X0+X1)/2; h=(X1-X0)/2
top=[(c+v*h,Y0-RISE*(1-v*v)) for v in u]; bot=[(c+v*(h-24),Y0+TH-RISE*(1-v*v)*.93) for v in u[::-1]]
s.lay(top+bot,-.03,lambda xx,yy: .12*np.exp(-np.abs(xx-X0)/30)+.12*np.exp(-np.abs(X1-xx)/30)+.05*sm(.55,1,(yy-(Y0-RISE*(1-((xx-c)/h)**2)))/TH))
wide=s.save('out/ribbon-wide.png',2100)

for name, im in (('wide', wide), ('compact', comp)):
    cv2.imwrite(f'../src/assets/pond/ribbon-{name}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 88])
