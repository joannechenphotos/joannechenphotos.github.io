"""Cuts the gilt frame out of its black background, leaving the opening clear."""
import cv2, numpy as np
im=cv2.imread('scan/frame.jpg'); H,W=im.shape[:2]; g=cv2.GaussianBlur(im.max(2),(0,0),2)
dark=(g<16).astype(np.uint8)
n,lab=cv2.connectedComponents(dark)
inside=(lab==lab[H//2,W//2]).astype(np.uint8)
border=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])); outside=(np.isin(lab,border[border>0])).astype(np.uint8)
outside=cv2.morphologyEx(outside,cv2.MORPH_OPEN,np.ones((25,25)))      # keep shadowed gaps in the carving
ys,xs=np.where(cv2.morphologyEx(inside,cv2.MORPH_OPEN,np.ones((41,41)))>0); box=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
hole=np.zeros((H,W),np.uint8); hole[box[1]:box[3],box[0]:box[2]]=1
solid=((outside|hole)==0).astype(np.uint8); solid=cv2.erode(solid,np.ones((5,5)))
a=cv2.GaussianBlur(solid*255,(0,0),2.2)
ys,xs=np.where(solid); c=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
out=np.dstack([im,a])[c[1]:c[3],c[0]:c[2]]; w,h=c[2]-c[0],c[3]-c[1]
print('opening, as %% of the frame: left %.2f top %.2f right %.2f bottom %.2f'%(100*(box[0]-c[0])/w,100*(box[1]-c[1])/h,100*(c[2]-box[2])/w,100*(c[3]-box[3])/h),'frame ratio %.4f'%(w/h),'opening ratio %.3f'%((box[2]-box[0])/(box[3]-box[1])))
o=cv2.resize(out,(840,round(840*h/w)),interpolation=cv2.INTER_AREA); cv2.imwrite('../src/assets/fine-art/frame.webp',o,[cv2.IMWRITE_WEBP_QUALITY,84]); print(o.shape)
