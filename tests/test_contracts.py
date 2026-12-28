import json,tempfile,unittest
from pathlib import Path
from supy_ai.data.validate import validate_record,validate_file
from inference.runtime import LocalModelRuntime, validate_chat_messages, format_chat_prompt

class DummyTokenizer:
    chat_template = None

class Contracts(unittest.TestCase):
 def test_valid_arabic(self):
  r={"messages":[{"role":"user","content":"مرحبا"},{"role":"assistant","content":"أهلا"}],"source":"synthetic","license":"CC0"}
  self.assertEqual(validate_record(r),[])
 def test_missing_license(self):
  r={"messages":[{"role":"user","content":"x"},{"role":"assistant","content":"y"}],"source":"s"}
  self.assertIn("missing_required_fields",validate_record(r))
 def test_bad_role(self):
  r={"messages":[{"role":"tool","content":"x"},{"role":"assistant","content":"y"}],"source":"s","license":"CC0"}
  self.assertIn("invalid_role_0",validate_record(r))
 def test_jsonl_file(self):
  r={"messages":[{"role":"user","content":"س"},{"role":"assistant","content":"ص"}],"source":"s","license":"CC0"}
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"x.jsonl"; p.write_text(json.dumps(r,ensure_ascii=False)+"\n",encoding="utf-8"); n,e=validate_file(p)
  self.assertEqual((n,e),(1,[]))
 def test_unhashable_role_and_split_are_rejected(self):
  r={"messages":[{"role":["user"],"content":"x"},{"role":"assistant","content":"y"}],"source":"s","license":"CC0","split":["train"]}
  errors=validate_record(r)
  self.assertIn("invalid_role_0",errors)
  self.assertIn("invalid_split",errors)
 def test_chat_message_contract_accepts_basic_turn(self):
  validate_chat_messages([{"role":"user","content":"مرحبا"}])
 def test_chat_message_contract_requires_user_last(self):
  with self.assertRaisesRegex(ValueError,"last_message_must_be_user"):
   validate_chat_messages([{"role":"user","content":"مرحبا"},{"role":"assistant","content":"أهلا"}])
 def test_chat_message_contract_rejects_system_after_user(self):
  with self.assertRaisesRegex(ValueError,"system_message_must_be_first"):
   validate_chat_messages([{"role":"user","content":"x"},{"role":"system","content":"y"}])
 def test_chat_message_contract_rejects_repeated_user_turn(self):
  with self.assertRaisesRegex(ValueError,"conversation_roles_must_alternate"):
   validate_chat_messages([{"role":"user","content":"x"},{"role":"user","content":"y"}])
 def test_fallback_chat_prompt_uses_real_line_breaks(self):
  prompt = format_chat_prompt([{"role":"user","content":"hello"}], DummyTokenizer())
  self.assertEqual(prompt, "[USER]\nhello\n[ASSISTANT]\n")
  self.assertNotIn("\\n", prompt)
 def test_no_remote_fallback(self):
  with tempfile.TemporaryDirectory() as d:
   rt=LocalModelRuntime(str(Path(d)/"absent"))
   with self.assertRaises(FileNotFoundError): rt.load()
 def test_unloaded_generation(self):
  with self.assertRaisesRegex(RuntimeError,"model_not_loaded"): LocalModelRuntime("missing").generate("hi")
if __name__=="__main__": unittest.main()
