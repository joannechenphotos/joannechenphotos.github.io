"""Splits each plate cut-out into its separate plants: one image per plant,
flower or sprig, written to scan/botanical/plants/. Parts that touch on the
plate stay together."""
import cv2, numpy as np, os, glob
SRC='scan/botanical/cutouts/'; OUT='scan/botanical/plants/'; os.makedirs(OUT,exist_ok=True)
for f in glob.glob(OUT+'*.png'): os.remove(f)
PLATES=['01-wisteria-garland','03-gourd-vine','04-arrowhead','05-solomons-seal','06-periwinkle']
for plate in PLATES:
    im=cv2.imread(SRC+plate+'.png',cv2.IMREAD_UNCHANGED); solid=(im[...,3]>40).astype(np.uint8)
    # a small gap (a broken outline, a stamen) should not split one plant in two
    joined=cv2.dilate(solid,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    n,lab,st,_=cv2.connectedComponentsWithStats(joined); k=0
    for i in sorted(range(1,n),key=lambda i:-st[i,4]):
        x,y,w,h,area=st[i]
        if area<2500 or max(w,h)<70: continue
        part=im[y:y+h,x:x+w].copy(); part[...,3]=np.where(lab[y:y+h,x:x+w]==i,part[...,3],0)
        k+=1; cv2.imwrite(f'{OUT}{plate[:2]}-{k:02d}.png',part)
    print(plate,k,'plants')
