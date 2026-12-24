#!/usr/bin/env python3
"""Use a page in the Chrome, Edge or Chromium that is already installed, and report what happened.

Steps run in order. Elements are named by their visible text, label or CSS selector.

  open URL             load a page
  fill NAME VALUE      type into a field, or choose an option in a list
  click NAME           press a button, link or anything else
  see TEXT             fail unless the text is visible
  unseen TEXT          fail if the text is visible
  shot FILE            save a full-page screenshot

Example:
  python .scrum/browse.py --width 375 open http://localhost:3000 fill "Your name" "Test Person"
    click "Send" see "Thank you" shot .scrum/evidence/US-1-sent.png

Exit 1 means a step failed or the page is broken. Python 3.10+; standard library only.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen

ARGUMENTS = {"open": 1, "fill": 2, "click": 1, "see": 1, "unseen": 1, "shot": 1}
PATIENCE = 5
TEXT_LIMIT = 3000
FIND = """name => {
  const shown = e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden'
  const clean = t => (t || '').replace(/\\s+/g, ' ').trim().toLowerCase()
  const want = clean(name)
  const all = s => [...document.querySelectorAll(s)]
  const labels = all('label').filter(l => l.control)
  const controls = all('button,a,input,select,textarea,summary,[role=button],[role=link],[role=tab],[role=checkbox],[onclick]')
  const words = e => [e.innerText, e.getAttribute('aria-label'), e.placeholder, e.type === 'submit' ? e.value : '', e.name].map(clean)
  let css = []
  try { css = all(name) } catch (error) { css = [] }
  const candidates = [
    ...labels.filter(l => clean(l.innerText) === want).map(l => l.control),
    ...controls.filter(e => words(e).includes(want)),
    ...css,
    ...labels.filter(l => clean(l.innerText).includes(want)).map(l => l.control),
    ...controls.filter(e => words(e).some(w => w.includes(want))),
    ...all('body *').filter(e => clean(e.innerText).includes(want)).reverse()]
  return candidates.find(shown)
}"""
CLICK = "name => { const e = (%s)(name); if (!e) return 'not found or not visible'; if (e.disabled) return 'disabled'; e.scrollIntoView({block: 'center'}); e.click(); return '' }" % FIND
FILL = """(name, value) => {
  const e = (%s)(name)
  if (!e) return 'not found or not visible'
  if (e.disabled || e.readOnly) return 'cannot be changed'
  if (!('value' in e)) return 'not a field'
  e.focus()
  if (e.tagName === 'SELECT') {
    const option = [...e.options].find(o => o.value === value || o.text.trim() === value) || [...e.options].find(o => o.text.includes(value))
    if (!option) return 'has no option ' + value + '; it offers: ' + [...e.options].map(o => o.text.trim()).join(', ')
    e.value = option.value
  } else {
    const type = e.tagName === 'TEXTAREA' ? HTMLTextAreaElement : HTMLInputElement
    Object.getOwnPropertyDescriptor(type.prototype, 'value').set.call(e, value)
  }
  e.dispatchEvent(new Event('input', {bubbles: true}))
  e.dispatchEvent(new Event('change', {bubbles: true}))
  return ''
}""" % FIND
SEES = "text => (document.body ? document.body.innerText : '').replace(/\\s+/g, ' ').toLowerCase().includes(text.replace(/\\s+/g, ' ').toLowerCase())"


def installed_browser():
    folders = [os.environ.get(name) for name in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    paths = [Path(folder) / program for folder in folders if folder
             for program in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")]
    paths += [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
              Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")]
    names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge")
    return next((str(path) for path in paths if path.is_file()), None) or next(filter(None, map(shutil.which, names)), None)


class PageChanged(Exception):
    pass


class Socket:
    def __init__(self, url):
        address = urlparse(url)
        self.stream = socket.create_connection((address.hostname, address.port), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.stream.sendall((f"GET {address.path} HTTP/1.1\r\nHost: {address.netloc}\r\nUpgrade: websocket\r\n"
                             f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        reply = b""
        while not reply.endswith(b"\r\n\r\n"):
            reply += self.read(1)
        if b" 101 " not in reply.split(b"\r\n")[0]:
            raise ConnectionError("the browser refused the connection")

    def read(self, size):
        data = b""
        while len(data) < size:
            part = self.stream.recv(size - len(data))
            if not part:
                raise ConnectionError("the browser closed")
            data += part
        return data

    def send(self, message):
        data, mask = json.dumps(message).encode(), os.urandom(4)
        size = bytes([128 | len(data)]) if len(data) < 126 else (
            struct.pack(">BH", 254, len(data)) if len(data) < 65536 else struct.pack(">BQ", 255, len(data)))
        self.stream.sendall(b"\x81" + size + mask + bytes(byte ^ mask[i % 4] for i, byte in enumerate(data)))

    def receive(self):
        message, final = b"", False
        while not final:
            first, size = self.read(2)
            final = bool(first & 128)
            if size == 126:
                size = struct.unpack(">H", self.read(2))[0]
            elif size == 127:
                size = struct.unpack(">Q", self.read(8))[0]
            message += self.read(size)
        return json.loads(message)


class Page:
    def __init__(self, url, width):
        self.socket, self.last, self.problems, self.notes, self.requests = Socket(url), 0, [], [], {}
        for domain in ("Page", "Runtime", "Network"):
            self.call(f"{domain}.enable")
        self.call("Emulation.setDeviceMetricsOverride", width=width, height=900, deviceScaleFactor=1, mobile=width < 600)

    def call(self, method, **params):
        self.last += 1
        wanted = self.last
        self.socket.send({"id": wanted, "method": method, "params": params})
        while True:
            message = self.socket.receive()
            if message.get("id") == wanted:
                if "error" in message:
                    text = message["error"]["message"]
                    raise (PageChanged if "navigated" in text or "context" in text else RuntimeError)(text)
                return message["result"]
            self.notice(message.get("method"), message.get("params", {}))

    def notice(self, event, params):
        if event == "Page.javascriptDialogOpening":
            self.notes.append(f"dialog accepted: {params['message']}")
            self.last += 1
            self.socket.send({"id": self.last, "method": "Page.handleJavaScriptDialog", "params": {"accept": True}})
        elif event == "Runtime.exceptionThrown":
            details = params["exceptionDetails"]
            self.problems.append("script error: " + details.get("exception", {}).get("description", details["text"]))
        elif event == "Runtime.consoleAPICalled" and params["type"] == "error":
            self.notes.append("console error: " + " ".join(str(a.get("value", a.get("description", ""))) for a in params["args"]))
        elif event == "Network.requestWillBeSent":
            self.requests[params["requestId"]] = params["request"]["url"]
        elif event == "Network.responseReceived" and params["response"]["status"] >= 400:
            self.failed(params["type"], f"{params['response']['status']} {params['response']['url']}")
        elif event == "Network.loadingFailed" and not params.get("canceled"):
            self.failed(params["type"], f"{params['errorText']} {self.requests.get(params['requestId'], '')}")

    def failed(self, kind, what):
        if not what.endswith("/favicon.ico"):
            broken = kind in ("Script", "Stylesheet", "Image", "Font")
            (self.problems if broken else self.notes).append(f"{kind.lower()} did not load: {what}")

    def run(self, function, *values):
        result = self.call("Runtime.evaluate", returnByValue=True,
                           expression=f"({function})({', '.join(map(json.dumps, values))})")
        if "exceptionDetails" in result:
            raise RuntimeError(result["exceptionDetails"]["text"])
        return result["result"].get("value")

    def until(self, attempt):
        deadline = time.monotonic() + PATIENCE
        while True:
            try:
                outcome = attempt()
            except PageChanged:
                outcome = "the page kept changing"
            if not outcome or time.monotonic() > deadline:
                return outcome
            time.sleep(0.1)

    def settle(self):
        time.sleep(0.3)
        return self.until(lambda: self.run("() => document.readyState === 'complete' ? '' : 'still loading'"))

    def act(self, function, *values):
        try:
            return self.run(function, *values)
        except PageChanged:
            return ""

    def step(self, action, values):
        if action == "open":
            return self.call("Page.navigate", url=values[0]).get("errorText") or self.settle()
        if action in ("click", "fill"):
            return self.until(lambda: self.act(CLICK if action == "click" else FILL, *values)) or self.settle()
        if action == "see":
            return self.until(lambda: "" if self.run(SEES, values[0]) else "not on the page")
        if action == "unseen":
            return "is on the page" if self.run(SEES, values[0]) else ""
        image = self.call("Page.captureScreenshot", format="png", captureBeyondViewport=True)
        Path(values[0]).parent.mkdir(parents=True, exist_ok=True)
        Path(values[0]).write_bytes(base64.b64decode(image["data"]))
        wide = self.run("() => document.documentElement.scrollWidth - innerWidth")
        if wide > 0:
            self.notes.append(f"{values[0]}: the page scrolls sideways by {wide} pixels")
        return ""


def parse_steps(words):
    steps, words = [], list(words)
    while words:
        action = words.pop(0)
        if action not in ARGUMENTS:
            raise ValueError(f"unknown step: {action}; use {', '.join(ARGUMENTS)}")
        values, words = words[:ARGUMENTS[action]], words[ARGUMENTS[action]:]
        if len(values) < ARGUMENTS[action]:
            raise ValueError(f"{action} needs {ARGUMENTS[action]} value(s)")
        steps.append((action, values))
    if not steps or steps[0][0] != "open":
        raise ValueError("start with: open URL")
    return steps


def connect(browser, profile, width):
    port = Path(profile) / "DevToolsActivePort"
    deadline = time.monotonic() + 30
    while not port.is_file() or not port.read_text().strip():
        if browser.poll() is not None or time.monotonic() > deadline:
            raise ConnectionError("the browser did not start")
        time.sleep(0.1)
    with urlopen(f"http://127.0.0.1:{port.read_text().split()[0]}/json") as reply:
        return Page(next(tab for tab in json.load(reply) if tab["type"] == "page")["webSocketDebuggerUrl"], width)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--width", type=int, default=1280, help="Page width in pixels; 375 is a phone")
    parser.add_argument("steps", nargs="+")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        steps = parse_steps(args.steps)
    except ValueError as error:
        parser.error(str(error))
    program = installed_browser()
    if not program:
        print("Not run: no Chrome, Edge or Chromium found")
        return 2
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        browser = subprocess.Popen([program, "--headless=new", "--disable-gpu", "--no-first-run", "--remote-debugging-port=0",
                                    f"--user-data-dir={profile}", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            page = connect(browser, profile, args.width)
            failed = False
            for action, values in steps:
                outcome = page.step(action, values)
                print(f"{'FAILED' if outcome else 'ok'}: {action} {' '.join(values)}" + (f": {outcome}" if outcome else ""))
                if outcome:
                    failed = True
                    break
            text = page.run("() => document.body ? document.body.innerText : ''")
        finally:
            browser.terminate()
            browser.wait()
    print("\nVisible text:\n" + text[:TEXT_LIMIT])
    for title, found in (("Problems", page.problems), ("Also seen", page.notes)):
        if found:
            print(f"\n{title}:\n- " + "\n- ".join(dict.fromkeys(found)))
    return 1 if failed or page.problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
