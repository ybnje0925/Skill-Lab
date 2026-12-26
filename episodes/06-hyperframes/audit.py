"""Validate MP4 streams and compare lossless source frames. python audit.py <frames-root>"""
from pathlib import Path
from PIL import Image
import json, shutil, sys, subprocess
root=Path(sys.argv[1])
output=Path(__file__).resolve().parent
def same(a,b):
    if a.read_bytes()==b.read_bytes(): return True
    with Image.open(a) as a1,Image.open(b) as b1:
        return a1.convert('RGBA').tobytes()==b1.convert('RGBA').tobytes()
def probe(name):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(output/'media'/(name+'.mp4'))]))
    assert len(data['streams'])==1
    s=data['streams'][0]
    fields=['codec_name','pix_fmt','width','height','r_frame_rate','nb_frames','duration']
    assert [s[k] for k in fields]==['h264','yuv420p',1080,1920,'30/1','450','15.000000']
    return {k:s[k] for k in fields}
report={}
dest=output/'screenshots'/'frames'
dest.mkdir(parents=True,exist_ok=True)
for name,dirs in [('a',['a-v2','a11-v2']),('b',['soft','soft11'])]:
    sets=[]
    for idx,folder in enumerate(dirs):
        slug=name+('-early' if idx else '')
        files=sorted((root/folder).glob('*.png'))
        assert len(files)==450
        sets.append(files)
        cut=[360,330][idx]
        report[slug]={**probe(slug),'loop_equal':same(files[0],files[-1]),'pause_duplicates':sum(same(files[204],files[i]) for i in range(204,222)),'cut_visible':not same(files[cut-1],files[cut])}
        for n in [0,72,77,78,79,141,204,240,300,329,330,345,359,360,363,375,396,425,426,449]:
            shutil.copyfile(files[n],dest/f'{slug}-{n}.png')
    for a,b in [(0,240),(240,426),(426,450)]:
        report[f'{name}_{a}_{b-1}_changed']=sum(not same(sets[0][i],sets[1][i]) for i in range(a,b))
    report[f'{name}_shift_30']=sum(same(sets[0][i],sets[1][i-30]) for i in range(360,426))
print(json.dumps(report,ensure_ascii=False,indent=2))
(output/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
