"""Standalone OCP CAD Viewer launcher that loads the bench on browser connection.

Install the versions listed in workbench_build123d.py; keep both files together.
Run: python workbench_viewer.py
Open http://localhost:3939/viewer, then orbit/zoom or toggle the named groups.
Optional: --view frame|blank|exploded --host 127.0.0.1 --port 3939
This local preview is not a production or multi-user CAD service.
"""

import argparse
from pathlib import Path
import subprocess
import sys
import threading

import ocp_viewer.server as server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--view", choices=("assembled", "frame", "blank", "exploded"), default="assembled")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3939)
    args = parser.parse_args()
    original_handle = server.handle

    class LoadingConnection:
        def __init__(self, ws):
            self.ws = ws

        def __getattr__(self, name):
            return getattr(self.ws, name)

        def __iter__(self):
            for raw in self.ws:
                yield raw
                # After the upstream handler registers the browser, load the
                # model. Upstream itself does not retain a model on refresh.
                if raw[:2] in ("L:", b"L:"):
                    threading.Thread(target=subprocess.run, args=([
                        sys.executable, str(Path(__file__).with_name("workbench_build123d.py")),
                        "--port", str(args.port), "--view", args.view,
                    ],), kwargs={"check": True}, daemon=True).start()

    server.handle = lambda viewer, ws: original_handle(viewer, LoadingConnection(ws))
    server.serve({"host": args.host, "port": args.port, "theme": "light", "up": "Z",
           "control": "orbit", "cursor_pivot": False, "zoom_to_cursor": False})
