"""Official Colab MCP + existing local dual-stack fix + cancellation-safe UI wait."""
import asyncio
from pathlib import Path
import runpy


async def await_proxy_connection(self, timeout=120):
    # A slow human click must not cancel the lifetime-long initialization task.
    try:
        await asyncio.wait_for(asyncio.gather(
            self.wss.connection_live.wait(), asyncio.shield(self._start_task)), timeout=timeout)
    except asyncio.TimeoutError:
        return


def main():
    compatibility = Path.home() / '.codex/mcp/colab-mcp-dualstack.py'
    if not compatibility.is_file():
        raise RuntimeError('The project\'s existing verified Windows MCP compatibility wrapper is missing')
    runpy.run_path(str(compatibility), run_name='colab_dualstack_compatibility')
    from colab_mcp.session import ColabProxyClient
    ColabProxyClient.await_proxy_connection = await_proxy_connection
    from colab_mcp import main as server_main
    server_main()


if __name__ == '__main__':
    main()
