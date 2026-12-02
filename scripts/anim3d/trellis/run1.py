import os,time,sys
os.environ['ATTN_BACKEND']='xformers'; os.environ['SPCONV_ALGO']='native'
os.environ['HF_HOME']='/data/instinct/trellis/hf'
sys.path.insert(0,'/data/instinct/trellis/repo')
import torch,pickle
from PIL import Image
t=time.time()
from trellis.pipelines import TrellisImageTo3DPipeline
p=TrellisImageTo3DPipeline.from_pretrained("microsoft/TRELLIS-image-large")
p.cuda(); print('load',time.time()-t,torch.cuda.memory_allocated()/1e9,flush=True)
im=Image.open('/data/instinct/trellis/face.jpg')
t=time.time()
out=p.run(im,seed=1,formats=['mesh'])
print('gen',time.time()-t,torch.cuda.max_memory_allocated()/1e9,flush=True)
m=out['mesh'][0]
import trimesh
v=m.vertices.cpu().numpy(); f=m.faces.cpu().numpy()
trimesh.Trimesh(v,f).export('/data/instinct/trellis/guard_face.obj')
print(v.shape,f.shape)
