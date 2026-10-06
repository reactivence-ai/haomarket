"""Encode actual CDP screencast frames at recorded timing, plus a labelled 4x copy."""
import json
from pathlib import Path
import subprocess
import sys
import imageio_ffmpeg

root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]).resolve()
assert folder.is_relative_to(root/'.audit')
frames=json.loads((folder/'frames.json').read_text())
assert len(frames)>2
lines=[]
for i,frame in enumerate(frames):
    file=(folder/frame['file']).resolve()
    assert file.is_relative_to(folder/'frames') and file.suffix=='.jpg'
    duration=max(.001,frames[i+1]['time']-frame['time']) if i+1<len(frames) else 1
    lines.extend(["file '"+frame['file']+"'",f'duration {duration:.6f}'])
lines.append("file '"+frames[-1]['file']+"'")
(folder/'recording.ffconcat').write_text('\n'.join(lines)+'\n')
exe=imageio_ffmpeg.get_ffmpeg_exe()
for speed,name in [(1,'carousel-real-time.mp4'),(4,'carousel-review-4x.mp4')]:
    command=[exe,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(folder/'recording.ffconcat'),'-vf',f'scale=1280:900:force_original_aspect_ratio=decrease,pad=1280:900:(ow-iw)/2:(oh-ih)/2,setpts=PTS/{speed},fps=24','-c:v','libx264','-preset','fast','-crf','25','-pix_fmt','yuv420p','-movflags','+faststart',str(folder/name)]
    subprocess.run(command,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
print(json.dumps({'frames':len(frames),'recorded_seconds':frames[-1]['time']-frames[0]['time'],'videos':['carousel-real-time.mp4','carousel-review-4x.mp4']}))
