"""Serve the 3-D viewer and live serial Digital Twin bridge: python scripts/serve_viewer.py [port],
then open http://127.0.0.1:<port>/viewer/ (default port 28767; the VTOL viewer uses 28765, the
thrust stand 28766).

Digital Twin serial bridge (localhost-only, stdlib termios on Linux/macOS or optional pyserial):
  GET  /api/serial/ports       -> JSON list of available serial ports + current connection state
  GET  /api/serial/stream      -> Server-Sent Events (SSE) stream of lines from the connected Arduino
  POST /api/serial/connect     -> JSON {"port": "/dev/ttyUSB0", "baud": 115200}
  POST /api/serial/disconnect  -> closes the active serial port
  POST /api/serial/send        -> JSON {"data": "t\n"}

Capture mode (http://127.0.0.1:<port>/viewer/?capture=1, or ?capture=gif for the animations, or
scripts/capture.py headless) POSTs images back: /__capture__/<name>.png, animation frames
/__frame__/<name>/<i>.png?ms=<how long it shows>, then /__movie__/<name>.gif?w=<width> writes
renders/<name>.gif (Pillow), and /__done__ when it has finished.

Only the viewer page, its manifest, the STLs, and the local serial bridge are served. It binds to
127.0.0.1, answers only to a 127.0.0.1/localhost Host header (no DNS rebinding), and accepts POSTs
only from its own page (Origin).
"""
import glob
import http.server
import io
import json
import os
import queue
import re
import select
import sys
import threading
import time
import urllib.parse

try:
    import termios
except ImportError:
    termios = None

try:
    import serial as pyserial
    from serial.tools import list_ports as serial_list_ports
except ImportError:
    pyserial = None
    serial_list_ports = None

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "renders")
GET_OK = re.compile(
    r"/viewer(/(index\.html|style\.css|app\.js|manifest\.json|gate\.json|pcb_guide\.html|kit/kit\.(css|js))?)?"
    r"|/viewer/vendor/(three\.module\.js|LICENSE|addons/(OrbitControls|STLLoader)\.js)"
    r"|/parts/(assembly|vitamins|as_built|print_ready)/[A-Za-z0-9_\-]+\.stl"
    r"|/pcb/[A-Za-z0-9_\-]+\.(stl|png|json|3mf)"
    r"|/renders/[A-Za-z0-9_\-]+\.(png|gif)"
    r"|/3mf/([A-Za-z0-9_\-]+/)?[A-Za-z0-9_\-]+\.3mf"
)
POST_OK = re.compile(r"/__capture__/([a-z0-9_\-]{1,60})\.png")
POST_FRAME = re.compile(r"/__frame__/([a-z0-9_\-]{1,60})/(\d{1,4})\.png\?ms=(\d{1,5})")
POST_MOVIE = re.compile(r"/__movie__/([a-z0-9_\-]{1,60})\.gif\?w=(\d{2,4})")
MAX_UPLOAD = 32 * 1024 * 1024
FRAMES, LOCK = {}, threading.Lock()
DONE = os.path.join(OUT, ".capture_done")


# ------------------------------------------------------------------ Live serial Digital Twin bridge
class SerialBridge:
    """Thread-safe USB serial reader/writer fanning out text lines to SSE browser clients."""

    def __init__(self):
        self._lock = threading.Lock()
        self._fd = None
        self._ser = None
        self._port = None
        self._baud = 115200
        self._stop = threading.Event()
        self._thread = None
        self._subs = set()

    def list_ports(self):
        ports = []
        if serial_list_ports is not None:
            for p in serial_list_ports.comports():
                if (p.hwid or "").lower() == "n/a" and (p.description or "").lower() == "n/a":
                    continue
                ports.append({"path": p.device, "desc": p.description or p.device})
        else:
            seen = set()
            for pat in ("/dev/ttyUSB*", "/dev/ttyACM*", "/dev/cu.usbserial*", "/dev/cu.usbmodem*"):
                for path in sorted(glob.glob(pat)):
                    if path not in seen:
                        seen.add(path)
                        ports.append({"path": path, "desc": os.path.basename(path)})
        with self._lock:
            return {"ports": ports, "connected": self._port is not None, "port": self._port, "baud": self._baud}

    def subscribe(self):
        q = queue.Queue(maxsize=256)
        with self._lock:
            self._subs.add(q)
        return q

    def unsubscribe(self, q):
        with self._lock:
            self._subs.discard(q)

    def _broadcast(self, event, payload):
        msg = f"event: {event}\ndata: {json.dumps(payload)}\n\n".encode("utf-8")
        with self._lock:
            subs = list(self._subs)
        for q in subs:
            try:
                q.put_nowait(msg)
            except queue.Full:
                try:
                    q.get_nowait()
                    q.put_nowait(msg)
                except queue.Empty:
                    pass

    def connect(self, port, baud=115200):
        self.disconnect()
        port = str(port).strip()
        baud = int(baud)
        if not port or not re.fullmatch(r"(/dev/[A-Za-z0-9._/\-]+|COM\d+)", port):
            raise ValueError(f"invalid serial port: {port!r}")
        if pyserial is not None:
            ser = pyserial.Serial(port, baudrate=baud, timeout=0.05)
            with self._lock:
                self._ser, self._port, self._baud = ser, port, baud
        elif termios is not None:
            fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
            try:
                attrs = termios.tcgetattr(fd)
                bconst = getattr(termios, f"B{baud}", None)
                if bconst is None:
                    raise ValueError(f"unsupported baud rate: {baud}")
                # Raw 8N1, no echo, no flow control
                attrs[0] = 0
                attrs[1] = 0
                attrs[2] = (attrs[2] & ~(termios.PARENB | termios.CSTOPB | termios.CSIZE)) | termios.CS8 | termios.CLOCAL | termios.CREAD
                attrs[3] = 0
                attrs[4] = bconst
                attrs[5] = bconst
                attrs[6][termios.VMIN] = 0
                attrs[6][termios.VTIME] = 0
                termios.tcsetattr(fd, termios.TCSANOW, attrs)
                termios.tcflush(fd, termios.TCIOFLUSH)
            except Exception:
                os.close(fd)
                raise
            with self._lock:
                self._fd, self._port, self._baud = fd, port, baud
        else:
            raise RuntimeError("install pyserial on Windows, or use Web Serial directly in Chrome/Edge")
        self._stop.clear()
        self._thread = threading.Thread(target=self._reader, daemon=True)
        self._thread.start()
        self._broadcast("status", {"connected": True, "port": port, "baud": baud})

    def disconnect(self):
        self._stop.set()
        t = self._thread
        if t and t.is_alive() and t is not threading.current_thread():
            t.join(timeout=1.0)
        with self._lock:
            was = self._port
            if self._ser is not None:
                try:
                    self._ser.close()
                except Exception:
                    pass
                self._ser = None
            if self._fd is not None:
                try:
                    os.close(self._fd)
                except Exception:
                    pass
                self._fd = None
            self._port = None
            self._thread = None
        if was is not None:
            self._broadcast("status", {"connected": False, "port": None, "baud": self._baud})

    def send(self, data):
        raw = str(data).encode("utf-8", errors="ignore")
        with self._lock:
            if self._ser is not None:
                self._ser.write(raw)
                self._ser.flush()
            elif self._fd is not None:
                os.write(self._fd, raw)
            else:
                raise RuntimeError("serial port not connected")

    def _reader(self):
        buf = b""
        while not self._stop.is_set():
            try:
                with self._lock:
                    ser, fd = self._ser, self._fd
                if ser is not None:
                    chunk = ser.read(256)
                elif fd is not None:
                    r, _, _ = select.select([fd], [], [], 0.05)
                    chunk = os.read(fd, 512) if r else b""
                else:
                    break
                if not chunk:
                    continue
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    text = line.decode("utf-8", errors="replace").strip("\r")
                    if text:
                        self._broadcast("line", {"t": int(time.time() * 1000), "line": text})
                if len(buf) > 4096:
                    buf = buf[-256:]
            except OSError as exc:
                self._broadcast("error", {"message": str(exc)})
                break
            except Exception as exc:
                self._broadcast("error", {"message": str(exc)})
                break
        with self._lock:
            if self._ser is not None:
                try:
                    self._ser.close()
                except Exception:
                    pass
                self._ser = None
            if self._fd is not None:
                try:
                    os.close(self._fd)
                except Exception:
                    pass
                self._fd = None
            self._port = None
        self._broadcast("status", {"connected": False, "port": None, "baud": self._baud})


BRIDGE = SerialBridge()


def write_gif(frames, path, width):
    """Frames [(PNG bytes, ms)] -> a looping GIF `width` px wide, one palette for all frames."""
    from PIL import Image
    ims = []
    for data, _ in frames:
        im = Image.open(io.BytesIO(data)).convert("RGB")
        ims.append(im.resize((width, round(im.height * width / im.width)), Image.Resampling.LANCZOS))
    pick = ims[::max(1, len(ims) // 12)]
    strip = Image.new("RGB", (width, sum(i.height for i in pick)))
    y = 0
    for i in pick:
        strip.paste(i, (0, y))
        y += i.height
    pal = strip.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    out = [i.quantize(palette=pal, dither=Image.Dither.NONE) for i in ims]
    out[0].save(path, save_all=True, append_images=out[1:], duration=[ms for _, ms in frames], loop=0,
                disposal=1, optimize=False)


class Handler(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def _local(self, scheme=""):
        port = self.server.server_address[1]
        return {f"{scheme}127.0.0.1:{port}", f"{scheme}localhost:{port}"}

    def _json(self, code, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if self.headers.get("Host") not in self._local():
            self.send_error(404)
            return
        if path == "/api/serial/ports":
            self._json(200, BRIDGE.list_ports())
            return
        if path == "/api/serial/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            q = BRIDGE.subscribe()
            try:
                init = f"event: status\ndata: {json.dumps(BRIDGE.list_ports())}\n\n".encode("utf-8")
                self.wfile.write(init)
                self.wfile.flush()
                while True:
                    try:
                        msg = q.get(timeout=15.0)
                        self.wfile.write(msg)
                        self.wfile.flush()
                    except queue.Empty:
                        self.wfile.write(b": keepalive\n\n")
                        self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass
            finally:
                BRIDGE.unsubscribe(q)
            return
        super().do_GET()

    def send_head(self):
        path = urllib.parse.urlsplit(self.path).path
        if self.headers.get("Host") not in self._local() or not GET_OK.fullmatch(path):
            self.send_error(404)
            return None
        return super().send_head()

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        if path.startswith("/api/serial/"):
            if self.headers.get("Host") not in self._local() or self.headers.get("Origin") not in self._local("http://"):
                self.send_error(403)
                return
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n > 0 else {}
            except Exception as exc:
                self._json(400, {"ok": False, "error": str(exc)})
                return
            try:
                if path == "/api/serial/connect":
                    BRIDGE.connect(body.get("port", ""), body.get("baud", 115200))
                    self._json(200, {"ok": True, **BRIDGE.list_ports()})
                elif path == "/api/serial/disconnect":
                    BRIDGE.disconnect()
                    self._json(200, {"ok": True, **BRIDGE.list_ports()})
                elif path == "/api/serial/send":
                    BRIDGE.send(body.get("data", ""))
                    self._json(200, {"ok": True})
                else:
                    self.send_error(404)
            except Exception as exc:
                self._json(400, {"ok": False, "error": str(exc)})
            return
        if self.path == "/__done__":
            if self.headers.get("Origin") not in self._local("http://"):
                self.send_error(403)
                return
            os.makedirs(OUT, exist_ok=True)
            with open(DONE, "w") as f:
                f.write("done\n")
            self._ok()
            return
        m, frame, movie = POST_OK.fullmatch(self.path), POST_FRAME.fullmatch(self.path), POST_MOVIE.fullmatch(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if not (m or frame or movie):
            self.send_error(404)
            return
        if self.headers.get("Host") not in self._local() or self.headers.get("Origin") not in self._local("http://") \
                or not (n == 0 if movie else 0 < n <= MAX_UPLOAD):
            self.send_error(403)
            return
        data = self.rfile.read(n) if n else b""
        if movie:
            with LOCK:
                got = FRAMES.pop(movie.group(1), {})
            if not got:
                self.send_error(400)
                return
            os.makedirs(OUT, exist_ok=True)
            write_gif([got[i] for i in sorted(got)], os.path.join(OUT, movie.group(1) + ".gif"), int(movie.group(2)))
            self._ok()
            return
        if not data.startswith(b"\x89PNG"):
            self.send_error(400)
            return
        if frame:
            with LOCK:
                FRAMES.setdefault(frame.group(1), {})[int(frame.group(2))] = (data, int(frame.group(3)))
            self._ok()
            return
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, m.group(1) + ".png"), "wb") as f:
            f.write(data)
        self._ok()

    def _ok(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 28767
    with Server(("127.0.0.1", port), Handler) as srv:
        print(f"viewer: http://127.0.0.1:{port}/viewer/   (captures go to {OUT})", flush=True)
        srv.serve_forever()
