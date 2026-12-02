T=$1
sed -e "s/s5gen/${T}gen/" -e "s/s5final/${T}final/" -e "s/s5solo/${T}solo/" composite_guard_s5.py | sed "s/joints-s5.json/joints-s7.json/" > composite_$T.py
bash ~/bin/hipo-scp "instinct@ssh.ai-oe.co:/home/malo/ComfyUI/output/contes/essais-anime/garde-magenta-${T}_00001_.mp4" /downloads/garde-magenta-$T-gen.mp4
mkdir -p ${T}gen; ffmpeg -y -loglevel error -i /downloads/garde-magenta-$T-gen.mp4 ${T}gen/f%03d.png
python3 composite_$T.py
python3 - <<PY
from PIL import Image, ImageDraw
fr=[1,6,11,16,21,31,41,46,56,66,81]
sh=Image.new('RGB',(216*len(fr),232))
for k,f in enumerate(fr):
    im=Image.open('${T}solo/f%03d.png'%f).resize((416,232)).crop((100,0,316,232)); ImageDraw.Draw(im).text((4,4),'f%03d'%f,fill=(255,255,0)); sh.paste(im,(k*216,0))
sh.save('${T}_strip.png')
PY
