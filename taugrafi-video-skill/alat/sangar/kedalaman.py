# peta kedalaman tiap foto (Depth Anything V2 Small, Apache-2.0) -> foto/<nama>.dalam.png ; dipakai foto hidup (paralaks)
import sys,glob,os,torch,numpy as np
from PIL import Image, ImageFilter
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
torch.set_num_threads(3); M='depth-anything/Depth-Anything-V2-Small-hf'; P=AutoImageProcessor.from_pretrained(M); N=AutoModelForDepthEstimation.from_pretrained(M).eval(); D=sys.argv[1]
for f in sorted(glob.glob(D+'/*.jpg')):
    o=f[:-4]+'.dalam.png'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f): continue
    im=Image.open(f).convert('RGB')
    with torch.no_grad(): d=N(**P(images=im,return_tensors='pt')).predicted_depth[0].numpy()
    a,b=np.percentile(d,1),np.percentile(d,99); d=np.clip((d-a)/(b-a+1e-6),0,1); q=Image.fromarray((d*255).astype(np.uint8)).resize((540,round(540*im.height/im.width)),Image.BICUBIC).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3)); q.save(o); print(os.path.basename(f),im.size,flush=True)
