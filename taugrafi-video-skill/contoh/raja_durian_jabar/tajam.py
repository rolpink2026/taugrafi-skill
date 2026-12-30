"""Perbesar potongan tegak foto 4x dengan Swin2SR (gratis, jalan di sini) -> sr/<nama>.png. python3 tajam.py nama asal fx fy [z]"""
import sys,time,torch,numpy as np
from PIL import Image
from transformers import AutoImageProcessor, Swin2SRForImageSuperResolution
torch.set_num_threads(2); n,src,fx,fy=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); z=float(sys.argv[5]) if len(sys.argv)>5 else 1
im=Image.open(src).convert('RGB'); W,H=im.size; cw=min(W,H*9/16)/z; ch=cw*16/9; x=min(max(0,fx*W-cw/2),W-cw); y=min(max(0,fy*H-ch/2),H-ch); c=im.crop((round(x),round(y),round(x+cw),round(y+ch)))
if c.width>460: c=c.resize((460,818),Image.LANCZOS)
M='caidas/swin2SR-realworld-sr-x4-64-bsrgan-psnr'; P=AutoImageProcessor.from_pretrained(M); N=Swin2SRForImageSuperResolution.from_pretrained(M).eval(); t=time.time(); a=np.asarray(c); S=192; L=16; h,w=a.shape[:2]; O=np.zeros((h*4,w*4,3),np.float32); B=np.zeros((h*4,w*4,1),np.float32)
for yy in range(0,h,S-2*L):
    for xx in range(0,w,S-2*L):
        y0,x0=min(yy,max(0,h-S)),min(xx,max(0,w-S)); q=Image.fromarray(a[y0:y0+S,x0:x0+S]); 
        with torch.no_grad(): r=N(**P(q,return_tensors='pt')).reconstruction[0].clamp(0,1).permute(1,2,0).numpy()
        r=r[:q.height*4,:q.width*4]; k=np.minimum(np.minimum(np.arange(r.shape[0])+1,np.arange(r.shape[0])[::-1]+1)[:,None],np.minimum(np.arange(r.shape[1])+1,np.arange(r.shape[1])[::-1]+1)[None]).clip(1,64)[...,None].astype(np.float32); O[y0*4:y0*4+r.shape[0],x0*4:x0*4+r.shape[1]]+=r*k; B[y0*4:y0*4+r.shape[0],x0*4:x0*4+r.shape[1]]+=k
        if x0+S>=w: break
    if yy+S>=h: break
o=Image.fromarray((O/B*255).round().astype(np.uint8)); o.save(f'sr/{n}.png'); print(n,c.size,'->',o.size,round(time.time()-t),'dtk')
