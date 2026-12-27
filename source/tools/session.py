"""Reference stdio client for the offline classroom checks. Never sends prompts."""
from contextlib import asynccontextmanager
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
import os,json
root=Path(__file__).resolve().parents[1]
@asynccontextmanager
async def chem(app=root/'dist',exe=root/'work'/'chemview'):
    params=StdioServerParameters(command=str(exe),args=['--root',str(app.resolve()),'mcp'])
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            init=await session.initialize()
            assert init.serverInfo.name=='chemview'
            async def tool(name,/,**arguments):
                answer=await session.call_tool(name,arguments)
                text=answer.content[0].text
                if answer.isError:raise ValueError(f'{name} {str(text)[:320]}')
                return json.loads(text)
            yield tool

def release_binary(folder, *, wine=False):
    """Select a CLI from an already trusted, local release for integration tests."""
    import hashlib,platform
    repo=Path(folder).resolve(strict=True)
    name='windows' if wine else {'Linux':'linux','Windows':'windows','Darwin':'darwin'}[platform.system()]
    machine='amd64' if wine else {'amd64':'amd64','x86_64':'amd64','aarch64':'arm64','arm64':'arm64'}[platform.machine().lower()]
    key=name+'-'+machine
    path=Path('runtime',key,'chemview.exe' if name=='windows' else 'chemview')
    trusted={k:v for v,k in (line.split('  ',1)for line in (repo/'SHA256SUMS').read_text().splitlines())}
    manifest=(repo/'distribution.json').read_bytes()
    assert hashlib.sha256(manifest).hexdigest()==trusted['distribution.json']
    exe=repo/path
    assert exe.resolve().is_relative_to(repo) and exe.is_file() and not exe.is_symlink()
    digest=hashlib.sha256(exe.read_bytes()).hexdigest()
    assert digest==trusted[path.as_posix()]==json.loads(manifest)['binaries'][key]
    print('verified test runtime',key,digest,flush=True)
    return exe
