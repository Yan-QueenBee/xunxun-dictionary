#!/usr/bin/env python3
"""
迅迅新华字典 · 本地服务器 + 在线查字代理 (via zdic.net)
"""
import http.server
import json
import re
import urllib.request
import urllib.parse
import os
import socketserver

PORT = 8899
DIR = os.path.dirname(os.path.abspath(__file__))

def fetch_char_from_zdic(char: str):  # -> dict or None
    """Scrape zdic.net for character data, return structured dict."""
    encoded = urllib.parse.quote(char)
    url = f"https://www.zdic.net/hans/{encoded}"

    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; XunxunDict/1.0)",
        "Accept": "text/html",
    })

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  [zdic error] {e}")
        return None

    result = {"char": char}

    # ── pinyin ──
    m = re.search(r'class="jbjs-reading__py"[^>]*>([^<]+)', html)
    if m: result["pinyin"] = m.group(1).strip()

    # ── meta rows: each row can have multiple badge+value pairs ──
    rows = re.findall(
        r'<div class="meta-row"[^>]*>(.*?)</div>',
        html, re.DOTALL
    )
    for row in rows:
        # Find ALL badge+value pairs within each row
        pairs = re.findall(
            r'class="meta-badge"[^>]*>\s*([^<]+)\s*</span>\s*'
            r'<(?:span|a)[^>]*class="meta-(?:value|pinyin|radical|zhuyin)[^"]*"[^>]*>\s*([^<]*)',
            row
        )
        for badge, val in pairs:
            badge = badge.strip()
            val = val.strip()
            if not val: continue
            if badge in ("拼音", "注音") and not result.get("pinyin"):
                result["pinyin"] = val
            elif badge == "部首":
                result["radical"] = val
            elif badge == "总笔画":
                try: result["strokes"] = int(val)
                except ValueError: pass
            elif badge == "字形结构":
                result["structure"] = val
            elif badge == "字形分析":
                result["etymology"] = val

    # ── definitions ──
    defs = re.findall(r'class="jbjs-item__def"[^>]*>([^<]+)', html)
    if defs: result["definitions"] = [d.strip() for d in defs if d.strip()]

    # ── examples ──
    examples = re.findall(r'class="jbjs-item__eg"[^>]*>([^<]+)', html)
    if examples: result["examples"] = [e.strip() for e in examples if e.strip()]

    return result if (result.get("pinyin") or result.get("definitions")) else None


def build_meaning(defs: list) -> str:
    if not defs: return "暂无释义"
    return "；".join(defs[:3])


# ── HTTP Handler ────────────────────────────────
class DictHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path.startswith("/api/char/"):
            char = urllib.parse.unquote(parsed.path.split("/api/char/")[1]).strip()
            if not char or len(char) > 2:
                self.send_json({"error": "invalid char"}, 400)
                return

            print(f"  🔍 {char} → zdic.net ...")
            data = fetch_char_from_zdic(char)

            if data is None:
                self.send_json({"error": "fetch failed", "char": char}, 502)
                return

            meaning = build_meaning(data.get("definitions", []))
            self.send_json({
                "char": char,
                "pinyin": data.get("pinyin", ""),
                "radical": data.get("radical", ""),
                "strokes": data.get("strokes", 0),
                "meaning": meaning,
                "structure": data.get("structure", ""),
                "etymology": data.get("etymology", ""),
                "_fromApi": True,
            })
            return

        super().do_GET()

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        if "/api/" in str(args[0]):
            print(f"  ✅ {args[0]}")


if __name__ == "__main__":
    print(f"📖 迅迅新华字典 · 服务地址: http://localhost:{PORT}")
    print(f"   在线查字: /api/char/&lt;汉字&gt; → zdic.net\n")
    with socketserver.TCPServer(("", PORT), DictHandler) as httpd:
        try: httpd.serve_forever()
        except KeyboardInterrupt: print("\n👋 再见！")
