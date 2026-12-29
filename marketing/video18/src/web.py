from PIL import Image;import glob,os,shutil
for f in glob.glob('sp/*.png')+glob.glob('sp/*.jpg'):
    im=Image.open(f);n=os.path.basename(f)[:-4]
    if n in('sc2',):continue
    im.save(f'web/sp/{n}.webp',quality=82,method=4)
for f in['base.css','scene.js','mix.mp3']:shutil.copy(f,'web/')
open('web/data.js','w').write(open('data.js').read())
