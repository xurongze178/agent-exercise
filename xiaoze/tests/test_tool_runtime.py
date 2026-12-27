import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from tool_guard import parse_and_validate
from tool_runtime import resolve_tool_reply


class ToolRuntimeTest(unittest.TestCase):
    def resolve(self, reply, memory="暂无", hint=""):
        ok, obj, reason = parse_and_validate(reply)
        return resolve_tool_reply(reply, memory, ok=ok, obj=obj, reason=reason, query_hint=hint)

    def test_save_memory_is_executed_locally(self):
        reply = '{"tool": "save_memory", "arguments": {"category": "family", "content": "儿子叫李强"}}'
        shown, result, memory, update, blocked, _ = self.resolve(reply)
        self.assertFalse(blocked)
        self.assertIn("李强", shown)
        self.assertIn("儿子=李强", memory)
        self.assertEqual(update, {"key": "儿子", "value": "李强"})

    def test_save_name_from_i_am(self):
        reply = '{"tool": "save_memory", "arguments": {"category": "profile", "content": "我是潘用生"}}'
        shown, result, memory, update, blocked, _ = self.resolve(reply)
        self.assertFalse(blocked)
        self.assertIn("姓名=潘用生", memory)
        self.assertEqual(update, {"key": "姓名", "value": "潘用生"})

    def test_recall_memory_uses_real_memory(self):
        reply = '{"tool": "recall_memory", "arguments": {"query": "儿子的名字"}}'
        shown, result, _, _, blocked, _ = self.resolve(reply, "儿子=李强（在太原工作）")
        self.assertFalse(blocked)
        self.assertTrue(result["found"])
        self.assertIn("李强", shown)

    def test_direct_name_question_does_not_use_model_reply(self):
        shown, result, _, _, blocked, _ = self.resolve(
            "一个完全错误的模型回答", "姓名=潘用生", "我叫什么来着")
        self.assertFalse(blocked)
        self.assertEqual(shown, "您叫潘用生。")
        self.assertTrue(result["found"])

    def test_spouse_name_question_uses_partner_memory(self):
        shown, result, _, _, blocked, _ = self.resolve(
            "一个完全错误的模型回答", "姓名=何宇泽；老伴=王谦", "我的老婆叫什么名字来着")
        self.assertFalse(blocked)
        self.assertEqual(shown, "您的老伴叫王谦。")
        self.assertEqual(result["key"], "老伴")

    def test_fabricated_claim_is_replaced(self):
        reply = "这个您没提过呢，您只说过妈妈和女儿。"
        ok, obj, reason = parse_and_validate(reply)
        shown, result, _, _, blocked, _ = resolve_tool_reply(
            reply, "姓名=潘用生", ok=ok, obj=obj, reason=reason, query_hint="你有女儿吗")
        self.assertFalse(blocked)
        self.assertNotIn("妈妈", shown)
        self.assertNotIn("女儿", shown)
        self.assertNotIn("只说过", shown)

    def test_supported_claim_is_kept(self):
        shown, _, _, _, blocked, _ = self.resolve(
            "这个没记着，您只说过儿子李强。", "姓名=王秀兰；儿子=李强", "你有儿子吗")
        self.assertFalse(blocked)
        self.assertIn("儿子李强", shown)

    def test_invalid_tool_becomes_safe_reply(self):
        reply = '{"tool": "create_order", "arguments": {"service": "food"}}'
        shown, result, _, _, blocked, _ = self.resolve(reply)
        self.assertTrue(blocked)
        self.assertNotIn("create_order", shown)
        self.assertEqual(result["code"], "INVALID_TOOL")

    def test_mcp_call_reports_not_connected(self):
        reply = '{"tool": "mcp_call", "arguments": {"server": "phone", "tool": "phone_prepare_order", "arguments": {}}}'
        shown, result, _, _, blocked, _ = self.resolve(reply)
        self.assertFalse(blocked)
        self.assertIn("还没连上", shown)
        self.assertEqual(result["code"], "MCP_NOT_CONNECTED")

    def test_reminder_tool_has_human_reply(self):
        reply = '{"tool": "set_reminder", "arguments": {"time": "2026-12-17 08:00", "content": "吃药"}}'
        shown, result, _, _, blocked, _ = self.resolve(reply)
        self.assertFalse(blocked)
        self.assertEqual(shown, "好，我帮您设这个提醒。")
        self.assertEqual(result["tool"], "set_reminder")
        self.assertNotIn("{", shown)

    def test_health_tool_has_human_reply(self):
        reply = '{"tool": "query_health", "arguments": {"metric": "sleep", "period": "last_week"}}'
        shown, result, _, _, blocked, _ = self.resolve(reply)
        self.assertFalse(blocked)
        self.assertEqual(shown, "好，我帮您查一下健康数据。")
        self.assertEqual(result["tool"], "query_health")
        self.assertNotIn("{", shown)


if __name__ == "__main__":
    unittest.main()
