#!/usr/bin/env python3
"""
run_editor.py - Local server & ROM build bridge for MSX1 SCREEN 2 Title Editor.
Runs on http://localhost:8080 and handles instant ROM rebuilds upon saving.
"""

import os
import sys
import json
import subprocess
import webbrowser
from http.server import SimpleHTTPRequestHandler, HTTPServer
import socketserver

PORT = 8080
WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITOR_DIR = os.path.join(WORKSPACE_DIR, "tools", "editor")

class TitleEditorHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=EDITOR_DIR, **kwargs)

    def do_POST(self):
        if self.path == "/api/save_title":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode("utf-8"))
                c_code = data.get("c_code", "")

                if not c_code:
                    self.send_error_response("No C code provided.")
                    return

                # Write to src/data/title_data.c
                target_path = os.path.join(WORKSPACE_DIR, "src", "data", "title_data.c")
                with open(target_path, "w") as f:
                    f.write(c_code)

                # Rebuild ROM
                proc = subprocess.run(
                    ["make"],
                    cwd=WORKSPACE_DIR,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )

                if proc.returncode != 0:
                    self.send_error_response(f"Make failed:\n{proc.stderr}")
                    return

                rom_path = os.path.join(WORKSPACE_DIR, "dist", "robodog.rom")
                rom_size = os.path.getsize(rom_path) if os.path.exists(rom_path) else 0

                resp = {
                    "success": True,
                    "message": "ROM rebuild completed successfully!",
                    "rom_size": rom_size
                }
                self.send_json_response(resp)
                print(f"[OK] Title screen saved and ROM rebuilt successfully ({rom_size} bytes).")

            except Exception as e:
                self.send_error_response(str(e))
        else:
            self.send_error(404, "Not Found")

    def send_json_response(self, obj):
        res = json.dumps(obj).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(res)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(res)

    def send_error_response(self, msg):
        res = json.dumps({"success": False, "error": msg}).encode("utf-8")
        self.send_response(500)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(res)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(res)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

def main():
    os.chdir(WORKSPACE_DIR)
    
    # Try preferred port, or fall back to an available port
    port = PORT
    for p in range(PORT, PORT + 20):
        try:
            server = socketserver.TCPServer(("", p), TitleEditorHandler)
            port = p
            break
        except OSError:
            continue
    else:
        print(f"Could not bind to any port from {PORT} to {PORT+20}")
        sys.exit(1)

    url = f"http://localhost:{port}"
    print("=" * 60)
    print(f"🎮 ROBODOG MSX1 Title Screen Editor Server")
    print(f"📍 Server running at: {url}")
    print(f"💡 You can edit pixels, resolve clashes, and click 'ROMに反映＆ビルド'")
    print(f"🛑 Press Ctrl+C to stop the server.")
    print("=" * 60)

    try:
        webbrowser.open(url)
    except Exception:
        pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()

if __name__ == "__main__":
    main()
