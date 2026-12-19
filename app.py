"""Tiny web UI (standard library only): python app.py -> http://localhost:8000"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from agent import handle
PAGE = """<!doctype html><html lang=fa dir=rtl><meta charset=utf-8>
<meta name=viewport content='width=device-width,initial-scale=1'><title>Reza Agent</title>
<style>body{font-family:system-ui;max-width:720px;margin:auto;padding:20px;background:#101827;color:#fff}
#log{white-space:pre-wrap;background:#1b2942;border-radius:16px;padding:16px;min-height:300px}
form{display:flex;gap:8px;margin-top:12px}input{flex:1;padding:14px;border-radius:12px;border:0}
button{padding:14px 20px;border:0;border-radius:12px;background:#e63946;color:white}</style>
<h1>🤖 Reza Agent</h1><p>ایجنت شخصی تو؛ با حافظه، کارها و تأیید قبل از کارهای حساس.</p>
<div id=log>سلام رضا! بگو: «یادت باشد ...» یا «کار: ...»</div>
<form id=f><input id=m placeholder='پیامت را بنویس…' autocomplete=off><button>بفرست</button></form>
<script>f.onsubmit=async e=>{e.preventDefault();let t=m.value;m.value='';
log.textContent+='\\n\\nتو: '+t;let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:t})});
let j=await r.json();log.textContent+='\\nایجنت: '+j.text}</script></html>"""
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers()
        self.wfile.write(PAGE.encode())
    def do_POST(self):
        data=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        reply=handle(data.get("message",""))
        body=json.dumps({"text":reply.text,"needs_approval":reply.needs_approval},ensure_ascii=False).encode()
        self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass
if __name__=="__main__": HTTPServer(("0.0.0.0",8000),H).serve_forever()
