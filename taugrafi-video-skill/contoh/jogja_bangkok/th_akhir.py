from PIL import Image
import numpy as np
im=Image.open('/dev/shm/thumb2/pratinjau3d/t_006.20.jpg').convert('RGB'); a=np.asarray(im,float); h=a.shape[0]; y=np.arange(h)[:,None,None]; k=np.clip((y-1735)/120,0,1); k=k*k*(3-2*k); a=a*(1-k)+np.array([6,18,44])*k
im=Image.fromarray(a.astype('uint8')); im.save('/tmp/claude-0/s/929158380875/scratchpad/kirim/thumbnail_jogja_bangkok.jpg',quality=93); im.resize((720,1280)).save('th.jpg')
