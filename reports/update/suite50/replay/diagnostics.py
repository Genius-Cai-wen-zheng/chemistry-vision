"""Capture resource availability around a requested measurement, without identifying the host."""
import argparse,os,platform,datetime,json
from collections import Counter
from pathlib import Path

def note():
    info=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
       os=platform.system(),release=platform.release(),machine=platform.machine(),python=platform.python_version(),
       affinity=sorted(os.sched_getaffinity(0)),nice=os.nice(0),load=os.getloadavg(),
       memKiB={},devices=sorted(k.name for k in Path('/dev/dri').glob('*')if k.is_char_device()),
       note='Linux 共享宿主。未采集设备序列号、窗口标题或文件路径。可用图形后端需结合浏览器实测能力判断。')
    for line in Path('/proc/meminfo').read_text().splitlines():
        key,v=line.split(':',1)
        if key in ('MemTotal','MemAvailable','SwapTotal','SwapFree'):info['memKiB'][key]=int(v.split()[0])
    for k in ['cpu.max','cpu.stat','cpu.pressure','cpuset.cpus.effective','memory.max','memory.current']:
        f=Path('/sys/fs/cgroup')/k
        if f.is_file():info[k]=f.read_text().strip()
    processes=Counter()
    for f in Path('/proc').glob('[0-9]*/stat'):
        try:
            text=f.read_text()
            name=text.split('(',1)[1].split(') ',1)[0]
            if name in ('chromium','firefox','ffmpeg','soffice.bin','blender','chemview')and text.split(') ',1)[1][0]!='Z':
                processes[name]+=1
        except (OSError,IndexError,UnicodeDecodeError):pass
    info['processCounts']=dict(processes)
    return info
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('file',type=Path);o=ap.parse_args()
    assert o.file.resolve().is_relative_to(Path('work/seewo-audit').resolve())
    o.file.parent.mkdir(exist_ok=True,parents=True)
    with o.file.open('x')as f:json.dump(note(),f,ensure_ascii=False,indent=1)
