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
