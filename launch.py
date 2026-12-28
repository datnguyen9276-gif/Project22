"""Mở website trên máy cá nhân. Chỉ lắng nghe tại địa chỉ loopback."""
import argparse
import os
import socket
import threading
import time
import webbrowser
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")


def reserve_port(preferred):
    for port in range(preferred, min(preferred+25, 65536)):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.bind(("127.0.0.1", port))
            return sock
        except OSError:
            sock.close()
    raise RuntimeError("Khong tim thay cong trong. Chay python launch.py --port 9000.")


def main():
    import uvicorn
    from app.main import app
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-browser",action="store_true")
    parser.add_argument("--port",type=int,default=8000)
    args = parser.parse_args()
    os.chdir(Path(__file__).resolve().parent)
    with reserve_port(args.port) as sock:
        port = sock.getsockname()[1]
        url = f"http://127.0.0.1:{port}/"
        print(f"Segma | Project 22\nWebsite: {url}\nAPI: {url}docs\nCtrl+C de dung may chu.",flush=True)
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1",port=port))
        if not args.no_browser:
            def show():
                for _ in range(300):
                    if server.started:
                        webbrowser.open(url, new=2)
                        return
                    time.sleep(.1)
            threading.Thread(target=show,daemon=True).start()
        server.run(sockets=[sock])
        if not server.started:
            raise SystemExit(1)


if __name__=="__main__":
    main()
