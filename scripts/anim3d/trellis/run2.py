import os,time,sys
os.environ['ATTN_BACKEND']='xformers'; os.environ['SPCONV_ALGO']='native'
os.environ['HF_HOME']='/data/instinct/trellis/hf'
sys.path.insert(0,'/data/instinct/trellis/repo')
import torch,trimesh
from PIL import Image
from trellis.pipelines import TrellisImageTo3DPipeline
p=TrellisImageTo3DPipeline.from_pretrained("microsoft/TRELLIS-image-large"); p.cuda()
D='/data/instinct/trellis/'
ims=[Image.open(D+n) for n in ('face.jpg','profile.jpg','back.jpg')]
pre=[p.preprocess_image(i) for i in ims]
for n,i in zip(('face','profile','back'),pre): i.save(D+n+'_pre.png'); print(n,i.size)
for seed in (1,2):
  for mode in ('stochastic',):
    t=time.time()
    out=p.run_multi_image(pre,seed=seed,formats=['mesh'],preprocess_image=False,mode=mode)
    m=out['mesh'][0]
    trimesh.Trimesh(m.vertices.cpu().numpy(),m.faces.cpu().numpy()).export(D+f'guard_multi_s{seed}.obj')
    print('multi',seed,mode,time.time()-t,m.vertices.shape,m.faces.shape,torch.cuda.max_memory_allocated()/1e9,flush=True)
