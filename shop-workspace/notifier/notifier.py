import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class NotifyHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length) or b"{}")
        print(f"notify: order {payload.get('order_id')} total {payload.get('total')}")
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"ok": true}')


port = int(os.environ.get("NOTIFIER_PORT", 9000))
print(f"notifier listening on {port}")
HTTPServer(("127.0.0.1", port), NotifyHandler).serve_forever()
