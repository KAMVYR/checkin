# ============================================================
# FILE 1: api/checkin.py  (deploy this to Vercel)
# ============================================================
# Vercel serverless function. Receives a check-in ping, verifies
# the token, and logs it. The caller's public IP appears in the
# Vercel request logs automatically (X-Forwarded-For / source IP).
#
# Setup on Vercel:
#   1. Environment variable: CHECKIN_TOKEN = <a long random string>
#   2. Deploy (vercel CLI or GitHub repo)
#   3. View logs in: Project -> Observability/Logs -> filter path=/api/checkin

from http.server import BaseHTTPRequestHandler
import os
from urllib.parse import urlparse, parse_qs


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        params = parse_qs(urlparse(self.path).query)
        token = params.get("token", [""])[0]
        host = params.get("host", ["unknown"])[0]

        expected = os.environ.get("CHECKIN_TOKEN", "")
        if not expected or token != expected:
            self.send_response(403)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"forbidden")
            return

        # This line lands in the function logs. The caller's public IP
        # is recorded by Vercel on the request itself, so you'll see it
        # next to this entry in the dashboard.
        ip = (self.headers.get("x-vercel-forwarded-for")
              or self.headers.get("x-real-ip")
              or self.headers.get("x-forwarded-for")
              or "unknown")
        for k, v in self.headers.items():
            print(f"HDR {k}: {v}")
            print(f"CHECK-IN host={host} ip={ip}")

        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, format, *args):
        # Keep default logging so requests (and IPs) show up in Vercel logs
        super().log_message(format, *args)

