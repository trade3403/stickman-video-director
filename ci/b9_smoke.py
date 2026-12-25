import sys, json, subprocess, math
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path('skills/directing-stickman-videos/scripts').resolve()))
from b9_sketch_kit import SerialPen, draw_stroke, draw_handles, draw_cursor, make_circle, CANVAS_BG, RED, layout_rounded_text, INK
out=Path('output'); out.mkdir(exist_ok=True)
strokes=[]
p=SerialPen(strokes,1,0.3)
p.add_path('cup',[(260,240),(280,420),(440,420),(460,240),(260,240)],2)
p.add_path('cup',make_circle(465,325,45,55),1)
p.add_label('cup','a cup',280,450,42,2)
p.advance_to(10)
p.add_path('tea',[(290,320),(430,320)],1,color=RED)
p.add_label('tea','tea',320,345,40,1.5,color=RED)
p.advance_to(20)
p.add_label('phrase','a cup of tea',720,220,46,3)
p.add_path('phrase',[(720,285),(1050,285)],0.8,color=RED)
(out/'strokes.json').write_text(json.dumps(strokes))
lines=['This is a cup. Say a cup.','There is tea in the cup. Tea is a drink.','Put the words together. A cup of tea.']
for i,line in enumerate(lines):
    subprocess.run(['espeak-ng','-v','en-us','-s','135','-w',str(out/f'voice{i}.wav'),line],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/f'voice{i}.wav'),'-af','apad','-t','10',str(out/f'part{i}.wav')],check=True)
(out/'audio.txt').write_text(''.join(f"file 'part{i}.wav'\n" for i in range(3)))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(out/'audio.txt'),str(out/'voice.wav')],check=True)
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-i',str(out/'voice.wav'),'-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-t','30',str(out/'lesson.mp4')]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for n in range(720):
        t=n/24
        im=Image.new('RGB',(1280,720),CANVAS_BG); d=ImageDraw.Draw(im)
        dx=-180*max(0,min(1,(t-25)/2))
        for s in strokes:
            draw_stroke(d,s,t,offset=(dx if s['gid']=='phrase' else 0,0),ss=1)
        if 24.5<=t<27.5:
            draw_handles(d,(710+dx,210,355,90),ss=1)
            draw_cursor(d,730+dx,240,ss=1)
        _,paths=layout_rounded_text(lines[min(2,int(t//10))],100,620,29)
        for path in paths: d.line(path,fill=(86,86,86),width=2,joint='curve')
        if n in (120,360,624,696): im.save(out/f'frame-{n}.png')
        proc.stdin.write(im.tobytes())
finally:
    proc.stdin.close()
    if proc.wait(): raise RuntimeError('ffmpeg failed')
for f in out.glob('*.wav'): f.unlink()
(out/'audio.txt').unlink()
(out/'scope.txt').write_text('Technical smoke only; phrase-level captions, local synthetic voice, visual acceptance not performed.\n')
