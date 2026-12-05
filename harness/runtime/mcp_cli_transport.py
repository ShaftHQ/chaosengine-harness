"""Stdio and streamable-HTTP MCP client. Stdlib only. One call, then close."""

from __future__ import annotations

import json
import queue
import subprocess
import threading
import urllib.error
import urllib.request
from typing import Any

from runtime.mcp_cli_config import expand_env_vars, resolve_command

PROTOCOL = "2024-11-05"


class StdioMcpClient:
    def __init__(self, entry: dict):
        self.entry = entry
        self.proc = subprocess.Popen(  # nosec B603 - declared server command
            resolve_command(entry),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self._queue: queue.Queue[bytes] = queue.Queue()
        self._id = 0
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()
        timeout = int(entry.get("startupTimeoutSec") or 20)
        self.request(
            "initialize",
            {
                "protocolVersion": PROTOCOL,
                "capabilities": {},
                "clientInfo": {"name": "chaosengine-mcp-cli", "version": "1"},
            },
            timeout,
        )
        self.notify("notifications/initialized", {})

    def _read_loop(self) -> None:
        stdout = self.proc.stdout
        assert stdout is not None
        while True:
            line = stdout.readline()
            if not line:
                self._queue.put(b"")
                return
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1].strip() or b"0")
                while True:
                    header = stdout.readline()
                    if header in (b"\r\n", b"\n", b""):
                        break
                self._queue.put(stdout.read(length))
                continue
            if line.strip():
                self._queue.put(line)

    def _send(self, payload: dict) -> None:
        stdin = self.proc.stdin
        assert stdin is not None
        stdin.write(json.dumps(payload).encode("utf-8") + b"\n")
        stdin.flush()

    def notify(self, method: str, params: dict) -> None:
        self._send({"jsonrpc": "2.0", "method": method, "params": params})

    def request(self, method: str, params: dict | None, timeout: float) -> Any:
        self._id += 1
        ident = self._id
        self._send({"jsonrpc": "2.0", "id": ident, "method": method, "params": params or {}})
        import time

        deadline = time.monotonic() + float(timeout)
        while time.monotonic() < deadline:
            remaining = max(0.05, deadline - time.monotonic())
            try:
                raw = self._queue.get(timeout=min(0.2, remaining))
            except queue.Empty:
                if self.proc.poll() is not None:
                    raise RuntimeError(f"mcp server exited during {method}")
                continue
            if raw == b"":
                raise RuntimeError(f"mcp server closed during {method}")
            message = json.loads(raw.decode("utf-8"))
            if message.get("id") != ident:
                continue
            if "error" in message:
                raise RuntimeError(json.dumps(message["error"]))
            return message.get("result")
        raise TimeoutError(method)

    def list_tools(self) -> Any:
        return self.request("tools/list", {}, self.entry.get("callTimeoutSec") or 30)

    def list_resources(self) -> Any:
        return self.request("resources/list", {}, self.entry.get("callTimeoutSec") or 30)

    def call_tool(self, name: str, arguments: dict, timeout_sec: float) -> Any:
        return self.request("tools/call", {"name": name, "arguments": arguments}, timeout_sec)

    def read_resource(self, uri: str, timeout_sec: float) -> Any:
        return self.request("resources/read", {"uri": uri}, timeout_sec)

    def close(self) -> None:
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=2)


class HttpMcpClient:
    def __init__(self, entry: dict):
        self.entry = expand_env_vars(entry)
        self.url = str(self.entry["url"])
        self.session_id = ""
        timeout = int(self.entry.get("startupTimeoutSec") or 20)
        self.request(
            "initialize",
            {
                "protocolVersion": PROTOCOL,
                "capabilities": {},
                "clientInfo": {"name": "chaosengine-mcp-cli", "version": "1"},
            },
            timeout,
        )
        self.notify("notifications/initialized", {})

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        extra = self.entry.get("headers") or {}
        if isinstance(extra, dict):
            headers.update({str(key): str(value) for key, value in extra.items()})
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        return headers

    def _post(self, payload: dict, timeout: float) -> tuple[str, bytes]:
        request = urllib.request.Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers=self._headers(),
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:  # nosec B310
                session = response.headers.get("Mcp-Session-Id") or ""
                if session:
                    self.session_id = session
                content_type = response.headers.get("Content-Type", "")
                return content_type, response.read()
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")
            raise RuntimeError(detail or str(error)) from error

    def _messages(self, content_type: str, body: bytes) -> list[dict]:
        text = body.decode("utf-8", "replace")
        if "text/event-stream" in content_type or text.lstrip().startswith("data:"):
            messages = []
            for line in text.splitlines():
                if line.startswith("data:"):
                    raw = line[5:].strip()
                    if raw and raw != "[DONE]":
                        messages.append(json.loads(raw))
            return messages
        if not text.strip():
            return []
        parsed = json.loads(text)
        return parsed if isinstance(parsed, list) else [parsed]

    def notify(self, method: str, params: dict) -> None:
        self._post({"jsonrpc": "2.0", "method": method, "params": params}, self.entry.get("callTimeoutSec") or 30)

    def request(self, method: str, params: dict | None, timeout: float) -> Any:
        content_type, body = self._post(
            {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}},
            timeout,
        )
        for message in self._messages(content_type, body):
            if "error" in message:
                raise RuntimeError(json.dumps(message["error"]))
            if "result" in message:
                return message["result"]
        raise RuntimeError(f"empty MCP response for {method}")

    def list_tools(self) -> Any:
        return self.request("tools/list", {}, self.entry.get("callTimeoutSec") or 30)

    def list_resources(self) -> Any:
        return self.request("resources/list", {}, self.entry.get("callTimeoutSec") or 30)

    def call_tool(self, name: str, arguments: dict, timeout_sec: float) -> Any:
        return self.request("tools/call", {"name": name, "arguments": arguments}, timeout_sec)

    def read_resource(self, uri: str, timeout_sec: float) -> Any:
        return self.request("resources/read", {"uri": uri}, timeout_sec)

    def close(self) -> None:
        return None


def open_client(entry: dict):
    transport = entry.get("transport")
    if transport == "http":
        return HttpMcpClient(entry)
    if transport == "stdio":
        return StdioMcpClient(entry)
    raise ValueError(f"refused transport {transport}")
