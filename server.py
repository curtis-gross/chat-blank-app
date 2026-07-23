import http.server
import socketserver
import os
import json
import urllib.parse
import re
import cgi
import shutil
from datetime import datetime
from google.cloud import storage

PORT = int(os.environ.get('PORT', 8080))
DIRECTORY = os.getcwd()
BACKGROUNDS_DIR = os.path.join(DIRECTORY, 'backgrounds')
DATA_DIR = os.path.join(DIRECTORY, 'public', 'data')

# Ensure directories exist
os.makedirs(BACKGROUNDS_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

def extract_domain_slug(url_input):
    if not url_input:
        return ""
    if "://" not in url_input and "." in url_input:
        url_input = "https://" + url_input
    try:
        parsed = urllib.parse.urlparse(url_input)
        hostname = parsed.netloc or url_input
    except Exception:
        hostname = url_input
    hostname = re.sub(r'^https?://', '', hostname)
    hostname = re.sub(r'^www\.', '', hostname)
    parts = hostname.split('.')
    if len(parts) > 1:
        parts.pop()
    return "-".join(parts)

def upload_to_gcs(file_data, filename, bucket_name=None):
    if not bucket_name:
        bucket_name = os.environ.get('GCS_BUCKET_NAME', 'gecx_chat_background')
    if not bucket_name:
        print("Bucket name not specified and GCS_BUCKET_NAME env var not set.")
        return False
        
    try:
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(filename)
        blob.upload_from_string(file_data)
        print(f"Uploaded {filename} to GCS bucket {bucket_name}")
        return True
    except Exception as e:
        print(f"Failed to upload to GCS: {e}")
        return False

def fetch_from_gcs(filename, bucket_name=None):
    if not bucket_name:
        bucket_name = os.environ.get('GCS_BUCKET_NAME', 'gecx_chat_background')
    if not bucket_name:
        print("Bucket name not specified and GCS_BUCKET_NAME env var not set.")
        return None
        
    try:
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(filename)
        if blob.exists():
            print(f"Fetched {filename} from GCS bucket {bucket_name}")
            return blob.download_as_bytes()
        else:
            print(f"File {filename} not found in GCS bucket {bucket_name}")
            return None
    except Exception as e:
        print(f"Failed to fetch from GCS: {e}")
        return None

class BackgroundManagerHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/backgrounds':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            files = [f for f in os.listdir(BACKGROUNDS_DIR) if os.path.isfile(os.path.join(BACKGROUNDS_DIR, f)) and not f.startswith('.')]
            self.wfile.write(json.dumps(files).encode())
            return

        if self.path.startswith('/backgrounds/'):
            filename = os.path.basename(self.path.split('/')[-1])
            local_path = os.path.join(BACKGROUNDS_DIR, filename)
            
            # 1. Primary check: Google Cloud Storage (GCS)
            image_data = fetch_from_gcs(filename)
            if image_data:
                self.send_response(200)
                if filename.endswith('.jpg') or filename.endswith('.jpeg'):
                    self.send_header('Content-type', 'image/jpeg')
                elif filename.endswith('.png'):
                    self.send_header('Content-type', 'image/png')
                elif filename.endswith('.webp'):
                    self.send_header('Content-type', 'image/webp')
                elif filename.endswith('.svg'):
                    self.send_header('Content-type', 'image/svg+xml')
                else:
                    self.send_header('Content-type', 'application/octet-stream')
                self.end_headers()
                self.wfile.write(image_data)
                return

            # 2. Fallback check: Local Storage (backgrounds/)
            if os.path.exists(local_path):
                return super().do_GET()

        # Default: fall back to SimpleHTTPRequestHandler for static files
        return super().do_GET()

    def do_POST(self):
        if self.path == '/api/upload':
            try:
                ctype, pdict = cgi.parse_header(self.headers.get('content-type'))
                if ctype == 'multipart/form-data':
                    pdict['boundary'] = bytes(pdict['boundary'], "utf-8")
                    pdict['CONTENT-LENGTH'] = int(self.headers.get('content-length'))
                    form = cgi.FieldStorage(
                        fp=self.rfile,
                        headers=self.headers,
                        environ={'REQUEST_METHOD': 'POST',
                                 'CONTENT_TYPE': self.headers['Content-Type'],
                                 }
                    )
                    
                    domain = form.getvalue('domain')
                    fileitem = form['file']
                    
                    if not domain or not fileitem.filename:
                        self.send_error_response("Missing domain or file")
                        return

                    slug = extract_domain_slug(domain)
                    ext = os.path.splitext(fileitem.filename)[1]
                    if not ext:
                        ext = ".png" # fallback
                    
                    filename = f"{slug}{ext}"
                    file_data = fileitem.file.read()
                    
                    # Try to upload to GCS
                    gcs_success = upload_to_gcs(file_data, filename)
                    
                    if not gcs_success:
                        # Fallback to local storage
                        print("Falling back to local storage")
                        filepath = os.path.join(BACKGROUNDS_DIR, filename)
                        with open(filepath, 'wb') as f:
                            f.write(file_data)

                    # Save latest upload info
                    latest_info = {
                        "domain": domain,
                        "slug": slug,
                        "filename": filename,
                        "timestamp": datetime.now().isoformat()
                    }
                    with open(os.path.join(DATA_DIR, 'latest_upload.json'), 'w') as f:
                        json.dump(latest_info, f)

                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    
                    response_data = {
                        "status": "success",
                        "filename": filename,
                        "storage": "gcs" if gcs_success else "local"
                    }
                    self.wfile.write(json.dumps(response_data).encode())
                else:
                    self.send_error_response("Invalid content type")
            except Exception as e:
                self.send_error_response(str(e))
            return

        self.send_error(404, "Not Found")

    def send_error_response(self, message):
        self.send_response(400)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"status": "error", "message": message}).encode())

if __name__ == '__main__':
    print(f"Starting Background Manager Server on http://localhost:{PORT}")
    with socketserver.TCPServer(("", PORT), BackgroundManagerHandler) as httpd:
        httpd.serve_forever()
