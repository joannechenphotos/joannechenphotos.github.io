"""Paints the two watercolor ribbons. Original artwork, drawn entirely in code."""
import cv2, numpy as np
SS=2                                             # drawn at double size, then reduced
rng=np.random.default_rng(1906)
CALM=1.                                          # below 1 softens the watercolor patches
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
        yy,xx=np.mgrid[0:s.H,0:s.W].astype(np.float32); wob=3.2*SS
        m=cv2.remap(m,xx+(noise(s.H,s.W,46*SS,2)-.5)*wob,yy+(noise(s.H,s.W,46*SS,2)-.5)*wob,cv2.INTER_LINEAR)
        b=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),4.2*SS); m=(sm(.40,.60,b)*255).astype(np.uint8)   # soften corners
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
# Phones. This random state repeats the exact ribbon that was approved.
rng.bit_generator.state={'bit_generator':'PCG64','state':{'state': 123296894156406895132868141559615306109, 'inc': 107380763063501882780682104722903054727},'has_uint32':0,'uinteger':0}
comp=ribbon(900,280,112,788,36,140,40,
  mid=[(16,190),(60,178),(120,170),(180,172)],thick=[(16,104),(60,112),(120,120),(180,124)],notch=(52,186),fold=58,out='out/ribbon-compact.png',width=1100)

# Computers: an arched ribbon that folds back twice on each side.
def path(cmds,n=26):
    """Points along a path of straight lines and curves: ('L',p) or ('C',c1,c2,p)."""
    pts=[cmds[0]]
    for c in cmds[1:]:
        p0=np.array(pts[-1],float)
        if c[0]=='L': pts.append(tuple(c[1])); continue
        a,b,d=[np.array(q,float) for q in c[1:]]
        for t in np.linspace(0,1,n)[1:]: pts.append(tuple((1-t)**3*p0+3*(1-t)**2*t*a+3*(1-t)*t*t*b+t**3*d))
    return pts
rng=np.random.default_rng(1899); CALM=.62
W,H=1700,560
s=Sheet(W,H)
X0,X1,Y0,TH,RISE=268,1432,136,182,100
def along(xx,yy,p,q):                            # 0 at p, 1 at q
    p,q=np.array(p,float),np.array(q,float); d=q-p; return np.clip(((xx-p[0])*d[0]+(yy-p[1])*d[1])/(d@d),0,1)
bump=lambda t,c,w: np.exp(-((t-c)/w)**2)
for side in (0,1):
    m=(lambda pts: [(W-a,b) for a,b in pts]) if side else (lambda pts: pts)
    X=(lambda xx: W-xx) if side else (lambda xx: xx)
    # 1. the loose end, with its notch
    tail=path([(196,364),('C',(150,392),(92,350),(24,336)),('C',(48,372),(66,398),(84,424)),('C',(60,452),(40,480),(22,514)),('C',(104,492),(170,540),(252,520)),('C',(300,506),(300,440),(262,400)),('L',(196,364))])
    s.lay(m(tail),0,lambda xx,yy: .42*sm(160,262,X(xx))+.10*bump(X(xx),128,40))
    # 2. where it curls under the middle piece
    curl=path([(176,352),('C',(214,384),(262,392),(300,392)),('C',(322,430),(304,500),(252,520)),('C',(214,506),(226,452),(212,424)),('C',(204,402),(186,380),(176,352))])
    s.lay(m(curl),.10,lambda xx,yy: .56*sm(.62,.0,along(X(xx),yy,(214,372),(290,470)))+.12*bump(along(X(xx),yy,(214,372),(290,470)),.98,.16))
    # 3. the middle piece, a step behind the front
    mid=path([(150,206),('C',(196,214),(238,232),(300,246)),('L',(452,330)),('C',(452,392),(428,420),(388,428)),('C',(318,424),(238,392),(176,352)),('C',(166,300),(158,254),(150,206))])
    s.lay(m(mid),.02,lambda xx,yy: .50*sm(206,300,X(xx))*sm(450,300,yy)+.13*bump(along(X(xx),yy,(160,270),(400,400)),.30,.10)+.10*sm(.75,1.,along(X(xx),yy,(200,300),(410,420))))
    # 4. where that curls under the front
    curl=path([(292,318),('C',(330,300),(400,284),(462,272)),('C',(488,316),(470,400),(388,428)),('C',(338,414),(352,376),(330,352)),('C',(318,338),(300,330),(292,318))])
    s.lay(m(curl),.10,lambda xx,yy: .56*sm(.62,.0,along(X(xx),yy,(350,290),(430,390)))+.12*bump(along(X(xx),yy,(350,290),(430,390)),.98,.16))
# 5. the front, arched like a bridge
u=np.linspace(-1,1,80); c=(X0+X1)/2; h=(X1-X0)/2
top=[(c+v*h,Y0-RISE*(1-v*v)) for v in u]; bot=[(c+v*(h-24),Y0+TH-RISE*(1-v*v)*.93) for v in u[::-1]]
s.lay(top+bot,-.03,lambda xx,yy: .12*np.exp(-np.abs(xx-X0)/30)+.12*np.exp(-np.abs(X1-xx)/30)+.05*sm(.55,1,(yy-(Y0-RISE*(1-((xx-c)/h)**2)))/TH))
wide=s.save('out/ribbon-wide.png',2100)

for name, im in (('wide', wide), ('compact', comp)):
    cv2.imwrite(f'../src/assets/pond/ribbon-{name}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 88])
