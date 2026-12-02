#!/usr/bin/env python3
"""Minimal local OpenAI-compatible proxy for lab classes / KT4.

Keeps LLM_API_KEY only on the instructor's machine while students send
requests to http://<instructor-ip>:8090/v1/chat/completions.

Usage:
  LLM_API_KEY=sk-... python3 tools/llm-proxy.py
  LLM_UPSTREAM=https://generativelanguage.googleapis.com/v1beta/openai LLM_API_KEY=... python3 tools/llm-proxy.py
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import sys
import urllib.error
import urllib.request

HOST = os.environ.get("LLM_PROXY_HOST", "0.0.0.0")
PORT = int(os.environ.get("LLM_PROXY_PORT", "8090"))
UPSTREAM = os.environ.get("LLM_UPSTREAM", "https://api.openai.com/v1").rstrip("/")
API_KEY = os.environ.get("LLM_API_KEY", "")
MAX_TOKENS = int(os.environ.get("LLM_MAX_TOKENS", "256"))


class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/health"):
            self._send(200, json.dumps({"status": "ok", "upstream": UPSTREAM}).encode("utf-8"))
        else:
            self._send(404, b'{"error":"not found"}')

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self._send(404, b'{"error":"only POST /v1/chat/completions is supported"}')
            return
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 64_000:
            self._send(400, b'{"error":"invalid request size"}')
            return
        try:
            payload = json.loads(self.rfile.read(length))
        except json.JSONDecodeError:
            self._send(400, b'{"error":"invalid JSON"}')
            return

        payload["max_tokens"] = min(int(payload.get("max_tokens", MAX_TOKENS)), MAX_TOKENS)
        data = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if API_KEY:
            headers["Authorization"] = f"Bearer {API_KEY}"

        req = urllib.request.Request(f"{UPSTREAM}/chat/completions", data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = resp.read()
                self._send(resp.status, body)
        except urllib.error.HTTPError as e:
            self._send(e.code, e.read())
        except Exception as e:
            self._send(502, json.dumps({"error": str(e)}).encode("utf-8"))

    def _send(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    if not API_KEY and "localhost" not in UPSTREAM and "127.0.0.1" not in UPSTREAM:
        print("Warning: LLM_API_KEY is empty; set LLM_API_KEY unless proxying to local Ollama.", file=sys.stderr)
    server = ThreadingHTTPServer((HOST, PORT), ProxyHandler)
    print(f"LLM proxy listening on http://{HOST}:{PORT}/v1 -> {UPSTREAM} (max_tokens<={MAX_TOKENS})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
