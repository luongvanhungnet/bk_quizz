import asyncio
from types import SimpleNamespace
import unittest

from research_mcp_proxy import await_proxy_connection


class McpWaitTest(unittest.IsolatedAsyncioTestCase):
    async def test_timeout_keeps_initialization_alive_for_late_browser_connect(self):
        live = asyncio.Event()
        initialized = asyncio.Event()
        task = asyncio.create_task(initialized.wait())
        client = SimpleNamespace(wss=SimpleNamespace(connection_live=live), _start_task=task)
        try:
            await await_proxy_connection(client, timeout=0.01)
            self.assertFalse(task.cancelled())
            self.assertFalse(task.done())
            live.set()
            initialized.set()
            await await_proxy_connection(client, timeout=1)
            self.assertTrue(task.done())
            self.assertFalse(task.cancelled())
        finally:
            task.cancel()


if __name__ == '__main__':
    unittest.main()
