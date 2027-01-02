import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from highnode_protocol import HighNodeClient, HighNodeAPIError

class Handler(BaseHTTPRequestHandler):
    status = 200
    response_body = b'{"choices":[]}'
    received_headers = None
    received_body = None
    delay = 0
    def do_POST(self):
        import time
        type(self).received_headers = self.headers
        length = int(self.headers.get("Content-Length", "0"))
        type(self).received_body = self.rfile.read(length)
        if type(self).delay:
            time.sleep(type(self).delay)
        self.send_response(type(self).status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        try:
            self.wfile.write(type(self).response_body)
        except BrokenPipeError:
            pass
    def log_message(self, *_args):
        pass

class HighNodeClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
    def setUp(self):
        Handler.status, Handler.response_body = 200, b'{"choices":[]}'
        Handler.received_headers = Handler.received_body = None
        Handler.delay = 0
    def valid_request(self):
        return {"model": "highnode-n1", "messages": [{"role": "user", "content": "مرحبا"}]}
    def test_sends_arabic_json_and_bearer_token(self):
        result = HighNodeClient(self.base_url, "test-secret").create_chat_completion(self.valid_request())
        self.assertEqual(result, {"choices": []})
        self.assertEqual(Handler.received_headers.get("Authorization"), "Bearer test-secret")
        self.assertEqual(json.loads(Handler.received_body.decode())["messages"][0]["content"], "مرحبا")
    def test_invalid_request_fails_before_network(self):
        request = self.valid_request()
        request["messages"][0]["role"] = "tool"
        with self.assertRaisesRegex(ValueError, "invalid_chat_request"):
            HighNodeClient(self.base_url).create_chat_completion(request)
        self.assertIsNone(Handler.received_headers)
    def test_http_error_body_is_bounded(self):
        Handler.status, Handler.response_body = 502, b"x" * 9000
        with self.assertRaises(HighNodeAPIError) as caught:
            HighNodeClient(self.base_url).create_chat_completion(self.valid_request())
        self.assertEqual(caught.exception.status_code, 502)
        self.assertEqual(len(caught.exception.response_body), 8192)
    def test_rejects_bad_url_and_timeout(self):
        for url in ("ftp://example.com", "https://example.com?x=1", "not-a-url"):
            with self.assertRaises(ValueError):
                HighNodeClient(url)
        for timeout in (0, -1, 301, True):
            with self.assertRaises(ValueError):
                HighNodeClient(self.base_url, timeout=timeout)
    def test_rejects_invalid_json_response(self):
        Handler.response_body = b"not-json"
        with self.assertRaisesRegex(ValueError, "invalid_json"):
            HighNodeClient(self.base_url).create_chat_completion(self.valid_request())
    def test_timeout_is_reported(self):
        Handler.delay = 0.15
        with self.assertRaisesRegex(TimeoutError, "highnode_api_timeout"):
            HighNodeClient(self.base_url, timeout=0.03).create_chat_completion(self.valid_request())

if __name__ == "__main__":
    unittest.main()
