#!/usr/bin/env python3
"""Zishu Voice - ElevenLabs voice studio. API key only from environment."""
import base64, hashlib, hmac, json, os, re, time, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie

PORT = int(os.environ.get("PORT", "8000"))
API_KEY = os.environ.get("ELEVENLABS_API_KEY", "")
ACCESS_PIN = os.environ.get("ACCESS_PIN", "1234")
MOCK = os.environ.get("MOCK_MODE", "") == "1"
MAX_CHARS = 1000
RATE = {}  # ip -> [timestamps]
MOCK_MP3 = base64.b64decode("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")
HERE = os.path.dirname(os.path.abspath(__file__))

def session_token():
    return hmac.new(ACCESS_PIN.encode(), b"zishu-voice-session", hashlib.sha256).hexdigest()

def api(method, path, data=None, headers=None, raw=False):
    req = urllib.request.Request("https://api.elevenlabs.io" + path, data=data, method=method)
    req.add_header("xi-api-key", API_KEY)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
            return body if raw else json.loads(body or b"{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        msg = "ElevenLabs error. Please try again."
        try:
            d = json.loads(detail).get("detail", {})
            if isinstance(d, dict) and d.get("message"):
                msg = d["message"]
        except Exception:
            pass
        raise RuntimeError(msg)

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def authed(self):
        c = SimpleCookie(self.headers.get("Cookie", ""))
        return "zv_session" in c and hmac.compare_digest(c["zv_session"].value, session_token())

    def read_body(self, limit=35_000_000):
        n = int(self.headers.get("Content-Length", 0))
        if n > limit:
            raise RuntimeError("File too large. Maximum total upload is 30 MB.")
        return self.rfile.read(n)

    def rate_ok(self):
        now = time.time()
        hits = [t for t in RATE.get(self.client_address[0], []) if now - t < 3600]
        RATE[self.client_address[0]] = hits
        if len(hits) >= 20:
            return False
        hits.append(now)
        return True

    def do_GET(self):
        if self.path == "/health":
            return self.send_json({"ok": True, "mock": MOCK, "key_set": bool(API_KEY)})
        if self.path == "/robots.txt":
            body = b"User-agent: *\nAllow: /\n"
            self.send_response(200); self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            return self.wfile.write(body)
        if self.path == "/api/voices":
            if not self.authed():
                return self.send_json({"error": "Enter PIN first."}, 401)
            if MOCK:
                return self.send_json({"voices": [
                    {"voice_id": "mock1", "name": "Demo Voice (Mock)", "category": "premade"},
                    {"voice_id": "mock2", "name": "My Clone (Mock)", "category": "cloned"}]})
            if not API_KEY:
                return self.send_json({"error": "Server API key is not set. Add ELEVENLABS_API_KEY in Render environment."}, 500)
            try:
                d = api("GET", "/v1/voices")
                voices = [{"voice_id": v["voice_id"], "name": v["name"],
                           "category": v.get("category", "")} for v in d.get("voices", [])]
                return self.send_json({"voices": voices})
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 502)
        # static index
        try:
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                body = f.read()
        except FileNotFoundError:
            return self.send_json({"error": "Not found"}, 404)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            if self.path == "/api/login":
                data = json.loads(self.read_body(10000) or b"{}")
                if hmac.compare_digest(str(data.get("pin", "")), ACCESS_PIN):
                    body = json.dumps({"ok": True}).encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Set-Cookie",
                        f"zv_session={session_token()}; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    return self.wfile.write(body)
                return self.send_json({"error": "Wrong PIN."}, 401)

            if not self.authed():
                return self.send_json({"error": "Enter PIN first."}, 401)
            if not self.rate_ok():
                return self.send_json({"error": "Too many requests. Wait one hour."}, 429)

            if self.path == "/api/tts":
                data = json.loads(self.read_body(100000) or b"{}")
                text = (data.get("text") or "").strip()
                voice = data.get("voice_id") or ""
                if not text:
                    return self.send_json({"error": "Write some text first."}, 400)
                if len(text) > MAX_CHARS:
                    return self.send_json({"error": f"Maximum {MAX_CHARS} characters per generation."}, 400)
                if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", voice):
                    return self.send_json({"error": "Choose a voice."}, 400)
                if MOCK:
                    audio = MOCK_MP3
                else:
                    if not API_KEY:
                        return self.send_json({"error": "Server API key is not set."}, 500)
                    payload = {"text": text, "model_id": "eleven_multilingual_v2",
                               "voice_settings": {
                                   "stability": float(data.get("stability", 0.5)),
                                   "similarity_boost": float(data.get("similarity", 0.75)),
                                   "style": 0.0, "use_speaker_boost": True}}
                    audio = api("POST", f"/v1/text-to-speech/{voice}",
                                data=json.dumps(payload).encode(),
                                headers={"Content-Type": "application/json",
                                         "Accept": "audio/mpeg"}, raw=True)
                self.send_response(200)
                self.send_header("Content-Type", "audio/mpeg")
                self.send_header("Content-Length", str(len(audio)))
                self.end_headers()
                return self.wfile.write(audio)

            if self.path == "/api/clone":
                ctype = self.headers.get("Content-Type", "")
                m = re.search(r"boundary=(.+)", ctype)
                if not m:
                    return self.send_json({"error": "Upload failed. Try again."}, 400)
                body = self.read_body()
                if MOCK:
                    return self.send_json({"voice_id": "mock-clone",
                                           "message": "Mock clone created (test mode)."})
                if not API_KEY:
                    return self.send_json({"error": "Server API key is not set."}, 500)
                # forward multipart as-is to ElevenLabs
                d = api("POST", "/v1/voices/add", data=body,
                        headers={"Content-Type": ctype})
                return self.send_json(d)

            if self.path == "/api/delete-voice":
                data = json.loads(self.read_body(10000) or b"{}")
                voice = data.get("voice_id") or ""
                if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", voice):
                    return self.send_json({"error": "Choose a voice."}, 400)
                if MOCK:
                    return self.send_json({"ok": True, "message": "Mock voice deleted."})
                if not API_KEY:
                    return self.send_json({"error": "Server API key is not set."}, 500)
                return self.send_json(api("DELETE", f"/v1/voices/{voice}"))

            return self.send_json({"error": "Not found"}, 404)
        except RuntimeError as e:
            return self.send_json({"error": str(e)}, 502)
        except Exception:
            return self.send_json({"error": "Something went wrong. Please try again."}, 500)

if __name__ == "__main__":
    print(f"Zishu Voice on port {PORT} mock={MOCK} key_set={bool(API_KEY)}")
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
