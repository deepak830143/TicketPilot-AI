"""Offline tests using the real Groq SDK and simulated HTTP responses."""
import io
import json
import unittest
from contextlib import redirect_stdout
import httpx
from main import Groq, ask, lookup_order_status


class OrderTests(unittest.TestCase):
    def test_lookup(self):
        self.assertEqual(lookup_order_status(" a123 ")["status"], "Shipped")
        self.assertEqual(lookup_order_status("X999")["status"], "not found")

    def simulate(self, order, status, sentence):
        requests = []

        def respond(request):
            data = json.loads(request.content)
            requests.append(data)
            if len(requests) == 1:
                self.assertEqual(data["tool_choice"], "auto")
                name = data["tools"][0]["function"]["name"]
                call = {"id": "call_1", "type": "function", "function": {
                    "name": name, "arguments": json.dumps({"order_id": order})}}
                message = {"role": "assistant", "content": None, "tool_calls": [call]}
            else:
                assistant, tool = data["messages"][-2:]
                self.assertEqual(tool["tool_call_id"], assistant["tool_calls"][0]["id"])
                self.assertEqual(tool["role"], "tool")
                self.assertEqual(json.loads(tool["content"]), {"order_id": order, "status": status})
                message = {"role": "assistant", "content": sentence}
            return httpx.Response(200, json={
                "id": "mock", "created": 1, "model": data["model"], "object": "chat.completion",
                "choices": [{"index": 0, "message": message,
                             "finish_reason": "tool_calls" if len(requests) == 1 else "stop"}]})

        with httpx.Client(transport=httpx.MockTransport(respond)) as http:
            client = Groq(api_key="offline-test", http_client=http)
            with redirect_stdout(io.StringIO()) as output:
                answer = ask(client, "Check order " + order)
            self.assertIn("tool_calls", output.getvalue())
            self.assertEqual(len(requests), 2)
            return answer

    def test_known(self):
        self.assertIn("Verified AI answer", self.simulate("A123", "Shipped", "Order A123 is shipped."))

    def test_unknown(self):
        self.assertIn("Verified AI answer", self.simulate("X999", "not found", "Order X999 was not found."))

    def test_wrong_answer(self):
        self.assertIn("Verified Python result", self.simulate("A123", "Shipped", "Order A123 is delivered."))

    def test_missing_id(self):
        self.assertIn("Please give", ask(None, "Where is my order?"))
