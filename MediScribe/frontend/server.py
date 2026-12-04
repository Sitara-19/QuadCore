from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json


FRONTEND_DIR = Path(__file__).resolve().parent
API_URL = "http://127.0.0.1:8000/prescription/scan"


class MediScribeHandler(SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def do_POST(self):
        if self.path != "/api/scan":
            self.send_error(404, "Endpoint not found")
            return

        try:
            content_type = self.headers.get("Content-Type", "")
            content_length = int(self.headers.get("Content-Length", "0"))

            if not content_type.startswith("multipart/form-data"):
                self.send_error(400, "Multipart form data required")
                return

            if content_length <= 0 or content_length > 12 * 1024 * 1024:
                self.send_error(413, "Invalid or oversized request")
                return

            body = self.rfile.read(content_length)

            request = Request(
                API_URL,
                data=body,
                headers={
                    "Content-Type": content_type,
                    "Accept": "application/json"
                },
                method="POST"
            )

            try:
                with urlopen(request, timeout=180) as response:
                    status = response.status
                    result = response.read()

            except HTTPError as error:
                status = error.code
                result = error.read()

            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(result)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(result)

        except (URLError, TimeoutError, OSError) as error:
            result = json.dumps({
                "detail": "Could not connect to the MediScribe API. Make sure the API server is running.",
                "error": str(error)
            }).encode("utf-8")

            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(result)))
            self.end_headers()
            self.wfile.write(result)

        except Exception as error:
            result = json.dumps({
                "detail": "Frontend server error.",
                "error": str(error)
            }).encode("utf-8")

            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(result)))
            self.end_headers()
            self.wfile.write(result)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8501), MediScribeHandler)
    print("MediScribe frontend running at http://127.0.0.1:8501")
    print("API connection: " + API_URL)
    print("Keep this window open while using the website.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nFrontend server stopped.")
        server.server_close()
