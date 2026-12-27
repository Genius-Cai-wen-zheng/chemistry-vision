"""Full-stream FFmpeg decode shared by distributed lesson and gallery audits."""
import json,subprocess
from checks import require
from evidence import sha

def moviecheck(f,decode):
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,codec_type,width,height,pix_fmt,duration,nb_frames,r_frame_rate','-of','json',str(f)],timeout=22))['streams']
    require(len(stream)==1 and stream[0]['codec_type']=='video','非单视频轨')
    s=stream[0]
    require(s.get('codec_name')=='h264' and s.get('pix_fmt')=='yuv420p' and float(s.get('duration',0))>0 and int(s.get('nb_frames',0))>5,'编码或帧数异常')
    require(s['width']>=600 and s['height']>=360,'视频分辨率过低')
    if decode:
        # Decode the full stream with errors fatal. Brightness/movement checks
        # are sampled at two frames per second; they do not prove chemistry.
        data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1','-i',str(f),'-an','-vf',
                    'fps=2,scale=96:54','-f','rawvideo','-pix_fmt','gray','pipe:1'],timeout=150)
        n=96*54;parts=[data[i:i+n]for i in range(0,len(data),n)]
        require(parts and len(parts[-1])==n,'未解码出完整画面')
        s.update(samples=len(parts),distinct=len(set(parts)),minLight=min(round(sum(x)/n,2)for x in parts),minRange=min(max(x)-min(x)for x in parts))
        require(s['distinct']>=2 and s['minLight']>9 and s['minRange']>12,'视频静止、黑屏或过暗')
    s['sha256']=sha(f)
    return s

