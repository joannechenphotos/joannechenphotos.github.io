import cv2, os
D='../src/assets/pond/'; os.makedirs(D,exist_ok=True)
c=cv2.imread('out/clean.png'); H,W=c.shape[:2]
cv2.imwrite(D+'pond.webp',c,[cv2.IMWRITE_WEBP_QUALITY,90])
cv2.imwrite(D+'pond-small.webp',cv2.resize(c,(800,round(800*H/W)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,45])
cv2.imwrite(D+'water-mask.webp',cv2.imread('out/mask.png',0),[cv2.IMWRITE_WEBP_QUALITY,80])
for f in sorted(os.listdir('out')):
    if f.startswith('lily-'): cv2.imwrite(D+f.replace('.png','.webp'),cv2.imread('out/'+f,cv2.IMREAD_UNCHANGED),[cv2.IMWRITE_WEBP_QUALITY,86])
