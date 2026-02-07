#!/usr/bin/env python3
import http.server
import socketserver
import webbrowser
import os

PORT = 8081

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"AI Interview Dashboard Server running at http://localhost:{PORT}")
        print(f"Serving files from: {os.getcwd()}")
        print(f"Opening browser automatically...")
        
        # Open browser automatically
        webbrowser.open(f'http://localhost:{PORT}/firstpage.html')
        
        print(f"Press Ctrl+C to stop the server")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped")