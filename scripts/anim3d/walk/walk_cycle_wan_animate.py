import json,time,urllib.request,os,subprocess,sys
API='http://127.0.0.1:8188';D=os.path.expanduser('~/animate-test')
for f,n in (('hero-profil.png','hero-profil.png'),('hero-skel-fbx01c1r.mp4','hero-skel-fbx01c1r.mp4')):
  r=subprocess.run(['curl','-s','-F','image=@%s/%s;filename=%s'%(D,f,n),'-F','overwrite=true',API+'/upload/image'],capture_output=True,text=True);print('up',r.stdout[:100],flush=True)
def call(path,data=None):
 req=urllib.request.Request(API+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=90) as r:return r.read()
LEN=17
W={
'1':{'class_type':'UNETLoader','inputs':{'unet_name':'Wan2_2-Animate-14B_fp8_e4m3fn_scaled_KJ.safetensors','weight_dtype':'default'}},
'2':{'class_type':'LoraLoaderModelOnly','inputs':{'model':['1',0],'lora_name':'lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors','strength_model':1.0}},
'3':{'class_type':'ModelSamplingSD3','inputs':{'model':['2',0],'shift':5.0}},
'4':{'class_type':'CLIPLoader','inputs':{'clip_name':'umt5_xxl_fp8_e4m3fn_scaled.safetensors','type':'wan','device':'default'}},
'5':{'class_type':'CLIPTextEncode','inputs':{'clip':['4',0],'text':'An anime young man with spiky black hair, green t-shirt and blue jeans, walking in place, strict side profile view facing right, head and face turned to the right in pure profile, eyes looking ahead to the right in the walking direction, only one eye visible, no eye contact with the camera, natural walking steps, clean anime style, plain light grey background'}},
'6':{'class_type':'CLIPTextEncode','inputs':{'clip':['4',0],'text':'blurry, distorted, extra limbs, text, watermark, realistic photo, looking at the camera, facing the camera, front view, three-quarter view, both eyes visible, eye contact, face turned toward the viewer'}},
'7':{'class_type':'VAELoader','inputs':{'vae_name':'wan_2.1_vae.safetensors'}},
'8':{'class_type':'CLIPVisionLoader','inputs':{'clip_name':'clip_vision_h.safetensors'}},
'9':{'class_type':'LoadImage','inputs':{'image':'hero-profil.png'}},
'10':{'class_type':'CLIPVisionEncode','inputs':{'clip_vision':['8',0],'image':['9',0],'crop':'none'}},
'11':{'class_type':'LoadVideo','inputs':{'file':'hero-skel-fbx01c1r.mp4'}},
'12':{'class_type':'GetVideoComponents','inputs':{'video':['11',0]}},
'19':{'class_type':'WanAnimateToVideo','inputs':{'positive':['5',0],'negative':['6',0],'vae':['7',0],'width':480,'height':832,'length':LEN,'batch_size':1,'continue_motion_max_frames':5,'video_frame_offset':0,'clip_vision_output':['10',0],'reference_image':['9',0],'pose_video':['12',0]}},
'20':{'class_type':'KSampler','inputs':{'model':['3',0],'positive':['19',0],'negative':['19',1],'latent_image':['19',2],'seed':20261203,'steps':4,'cfg':1.0,'sampler_name':'euler','scheduler':'simple','denoise':1}},
'21':{'class_type':'TrimVideoLatent','inputs':{'samples':['20',0],'trim_amount':['19',3]}},
'22':{'class_type':'VAEDecode','inputs':{'samples':['21',0],'vae':['7',0]}},
'23':{'class_type':'ImageFromBatch','inputs':{'image':['22',0],'batch_index':['19',4],'length':4096}},
'24':{'class_type':'CreateVideo','inputs':{'images':['23',0],'fps':16.0}},
'25':{'class_type':'SaveVideo','inputs':{'video':['24',0],'filename_prefix':'contes/essais-anime/anim-hero-profil-c5-s20261203','format':'mp4','codec':'h264'}},
}
t0=time.time()
try: res=json.loads(call('/prompt',{'prompt':W}))
except urllib.error.HTTPError as e: print('REJECT',e.read().decode()[:1500]);sys.exit(1)
pid=res['prompt_id'];print('submitted',pid,flush=True)
while True:
 h=json.loads(call('/history/'+pid)).get(pid)
 if h:
  print(h['status']['status_str'],round(time.time()-t0),'s')
  if h['status']['status_str']!='success': print(json.dumps(h['status'])[:2000])
  else: print(json.dumps(h['outputs'])[:400])
  break
 time.sleep(4)
