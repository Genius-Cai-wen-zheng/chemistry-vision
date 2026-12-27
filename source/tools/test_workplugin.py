"""Exercise the toolchain for the Work-native manifest in an actual Kimi plugin host."""
import json,os,subprocess
from pathlib import Path
def install_fixture(home,cli,env,outside,repository):
 import pexpect
 repo=Path(repository).resolve()
 installation=subprocess.run(['bash','install.sh','--work-only'],cwd=repo,env=env,capture_output=True,text=True,timeout=300,check=True)
 latest=json.loads(installation.stdout.splitlines()[-1])
 area=Path(latest['workspace']);assert area==home/'ChemistryVision'
 plugin=area/'Kimi-Work'/Path(latest['app']).name
 cfg=home/'.kimi-code'
 assert not (cfg/'mcp.json').exists() and not (cfg/'skills').exists()
 verify=subprocess.run([str(plugin/'cv-link'),'verify'],cwd=outside,env=env,capture_output=True,text=True,timeout=50,check=True)
 assert '778' in verify.stdout and '65' in verify.stdout
 tty=pexpect.spawn(str(cli),cwd=outside,env={**env,'TERM':'xterm-256color','COLORTERM':'truecolor'},encoding='utf-8',codec_errors='ignore',dimensions=(38,170),timeout=40)
 import pyte,time
 screen=pyte.Screen(170,38)
 stream=pyte.Stream(screen)
 def wait_for(text):
  until=time.monotonic()+40
  while time.monotonic()<until:
   try:
    data=tty.read_nonblocking(65536,timeout=.35)
    if '\x1b[6n' in data:tty.send('\x1b[1;1R')
    stream.feed(data)
   except pexpect.TIMEOUT: pass
   if text in '\n'.join(screen.display):return
  raise AssertionError('not shown: '+text+'\n'+'\n'.join(x.strip() for x in screen.display if x.strip()))
 try:
  wait_for('No session yet')
  tty.send('/plugins install '+str(plugin))
  wait_for('Kimi-Work/')
  time.sleep(.22)
  tty.send('\r')
  wait_for('Trust and install')
  tty.send('\x1b[B')
  time.sleep(.25)
  tty.send('\r')
  wait_for('Installed')
  wait_for('chemistry-vision')
 finally:
  # Leave time to flush and exit before pexpect sends signals. On a busy
  # host the 100 ms default can expire before a process is reaped.
  if tty.isalive():
   tty.send('\x03\x03')
   tty.expect([pexpect.EOF,pexpect.TIMEOUT],timeout=8)
  tty.delayafterterminate=1.5
  tty.ptyproc.delayafterterminate=1.5
  tty.close(force=True)
 installed=json.loads((cfg/'plugins/installed.json').read_text())
 info=installed['plugins'][0]
 assert info['id']=='chemistry-vision' and info['enabled'] and (Path(info['root'])/'skills/high-school-chemistry/SKILL.md').is_file()
 print('Native Work plugin, installed in a genuine Kimi Code plugin host. No global MCP or skill.',flush=True)
 return latest

