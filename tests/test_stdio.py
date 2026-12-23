"""Launch the actual stdio server in a child interpreter."""

import sys
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class StdioTests(unittest.IsolatedAsyncioTestCase):
    async def test_discover_and_call(self):
        params = StdioServerParameters(command=sys.executable, args=["-B", "-m", "zwcad_mechanical_mcp"])
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as client:
                await client.initialize()
                tools = (await client.list_tools()).tools
                self.assertEqual(len(tools), 6)
                self.assertTrue(all(tool.annotations.readOnlyHint for tool in tools))
                self.assertNotIn("zwm_active_counts", {tool.name for tool in tools})

                async def call(name, **kwargs):
                    result = await client.call_tool(name, kwargs)
                    self.assertFalse(result.isError, result.content)
                    return result.structuredContent

                data = await call("zwm_native_inspect", dxf="before.dxf", kind="DIMENSION", limit=1)
                self.assertEqual(data["matched"], 3)
                self.assertEqual(data["objects"][0]["handle"], "D1")
                req = [{"axis": "x", "start": 0, "end": 32}]
                data = await call("zwm_dimension_graph", dxf="before.dxf", requirements=req)
                self.assertEqual(data["uncovered"], 1)
                data = await call("zwm_dimension_graph", dxf="after.dxf", requirements=req)
                self.assertEqual(data["results"][0]["handles"], ["D4"])
                rules = [{"handle": "F1", "inward": [0, -1], "datums": ["A"]}]
                data = await call("zwm_gdt_review", dxf="before.dxf", rules=rules)
                self.assertEqual(data["issues"][0]["issue"], "wrong_direction")
                data = await call("zwm_gdt_plan", tip=[56, 20], inward=[0, -1], frame_xy=[92, 28])
                self.assertEqual(data["points"], [[56, 20], [56, 28], [92, 28]])
                data = await call("zwm_compare", before="before.dxf", after="after.dxf")
                self.assertEqual(data["count"], 2)
                data = await call("zwm_catalog_find", files=["demo.h", "demo.pgp"], query="slot")
                self.assertEqual(data["matches"], 3)
                bad = await client.call_tool("zwm_native_inspect", {"dxf": "../outside.dxf"})
                self.assertTrue(bad.isError)
                typo = await client.call_tool("zwm_gdt_review",
                                              {"dxf": "before.dxf", "rules": [{"handle": "F1", "datm": "A"}]})
                self.assertTrue(typo.isError)
