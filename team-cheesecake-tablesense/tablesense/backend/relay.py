"""TableSense relay (Team Cheesecake)

Turns ANY camera (RTSP / HTTP / USB / video file) into a browser-friendly MJPEG stream.
Browsers cannot read rtsp:// directly, so run this once, then paste the address into
TableSense > Live camera > IP / CCTV camera.

    python relay.py rtsp://user:pass@192.168.1.20:554/stream
    python relay.py 0                 (USB webcam number 0)
    python relay.py footage.mp4       (loops a video file as if it were live)

Then paste:  http://localhost:8090/video
"""
import argparse, threading, time
import cv2
from flask import Flask, Response

ap = argparse.ArgumentParser()
ap.add_argument("source", help="rtsp://..., http://..., camera number (0), or a video file")
ap.add_argument("--port", type=int, default=8090)
ap.add_argument("--host", default="127.0.0.1", help="use 0.0.0.0 to allow other computers")
ap.add_argument("--width", type=int, default=960, help="resize frames to this width")
ap.add_argument("--fps", type=float, default=10, help="frames per second to stream")
ap.add_argument("--quality", type=int, default=70, help="JPEG quality 1-100")
args = ap.parse_args()

src = int(args.source) if args.source.isdigit() else args.source
is_file = isinstance(src, str) and not src.lower().startswith(("rtsp://", "http://", "https://", "rtmp://"))

state = {"jpg": None, "ok": False, "err": "starting"}
lock = threading.Lock()


def grab():
    while True:
        cap = cv2.VideoCapture(src)
        if not cap.isOpened():
            state.update(ok=False, err="cannot open source, retrying")
            time.sleep(3)
            continue
        native = cap.get(cv2.CAP_PROP_FPS) or 25
        delay = 1.0 / min(args.fps, native) if is_file else 0
        last = 0.0
        while True:
            t = time.time()
            okf, frame = cap.read()
            if not okf:
                if is_file:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # loop the file
                    continue
                state.update(ok=False, err="stream lost, reconnecting")
                break
            if t - last < 1.0 / args.fps and not is_file:
                continue
            last = t
            h, w = frame.shape[:2]
            if w > args.width:
                frame = cv2.resize(frame, (args.width, int(h * args.width / w)))
            good, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, args.quality])
            if good:
                with lock:
                    state.update(jpg=buf.tobytes(), ok=True, err="")
            if delay:
                time.sleep(max(0, delay - (time.time() - t)))
        cap.release()
        time.sleep(2)


app = Flask(__name__)


@app.after_request
def cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"  # lets the dashboard read pixels
    r.headers["Cache-Control"] = "no-store"
    return r


def stream():
    prev = None
    while True:
        with lock:
            jpg = state["jpg"]
        if jpg is not None and jpg is not prev:
            prev = jpg
            yield b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(jpg) + jpg + b"\r\n"
        time.sleep(0.03)


@app.route("/video")
def video():
    return Response(stream(), mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/")
def status():
    return "TableSense relay: %s. Use /video" % ("streaming" if state["ok"] else state["err"])


if __name__ == "__main__":
    threading.Thread(target=grab, daemon=True).start()
    print("Relay running. Paste this into TableSense:  http://localhost:%d/video" % args.port)
    app.run(host=args.host, port=args.port, threaded=True)
