import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from datagen.common import tool_json
from gen_data import build_pool
from tool_guard import parse_and_validate


class McpSettingsTest(unittest.TestCase):
    def test_mcp_call_allows_nested_tool_field(self):
        reply = tool_json(
            "mcp_call",
            server="phone",
            tool="phone_search_food",
            arguments={"query": "牛肉面"},
        )
        ok, obj, reason = parse_and_validate(reply)
        self.assertTrue(ok, reason)
        self.assertEqual(obj["arguments"]["tool"], "phone_search_food")

    def test_mcp_call_rejects_invalid_tool_name(self):
        reply = tool_json(
            "mcp_call",
            server="phone",
            tool="../../shell",
            arguments={},
        )
        ok, _, reason = parse_and_validate(reply)
        self.assertFalse(ok)
        self.assertIn("合法工具名", reason)

    def test_generated_pool_has_mcp_and_no_retired_services(self):
        pool = build_pool()
        retired = (
            "服务预约", "助餐", "助洁", "助浴", "上门理发",
            "康复训练", "心理咨询", "文化娱乐",
        )
        texts = [
            "".join(message["content"] for message in sample["messages"])
            for samples in pool.values()
            for sample in samples
        ]
        self.assertFalse(any(term in text for term in retired for text in texts))
        self.assertTrue(any(sample["_meta"].get("tool") == "mcp_call" for sample in pool["tool_call"]))
        self.assertGreaterEqual(len(pool["tool_call"]), 460)


if __name__ == "__main__":
    unittest.main()
