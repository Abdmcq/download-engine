from http.server import BaseHTTPRequestHandler
import json
import yt_dlp

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            body = json.loads(post_data)
            url = body.get('url')
            if not url:
                self._send_response(400, {'error': 'URL is required'})
                return

            # استخدام yt-dlp لاستخراج المعلومات فقط، وليس التحميل
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                'nocheckcertificate': True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                # إرجاع المعلومات الأساسية كرابط مباشر وعنوان
                response_data = {
                    'title': info.get('title', 'No title'),
                    'download_url': info.get('url')
                }
                self._send_response(200, response_data)

        except Exception as e:
            self._send_response(500, {'error': str(e)})

    def _send_response(self, status_code, data):
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
