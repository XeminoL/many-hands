import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

COUNTER = Path(__file__).parent / "counter"
PORTS = range(8031, 8041)
SimpleHTTPRequestHandler.extensions_map[".js"] = "text/javascript"


def open_shop():
    serve = partial(SimpleHTTPRequestHandler, directory=COUNTER)
    for port in PORTS:
        try:
            return ThreadingHTTPServer(("127.0.0.1", port), serve)
        except OSError:
            continue
    raise SystemExit("No free port between 8031 and 8040")


if __name__ == "__main__":
    shop = open_shop()
    address = f"http://127.0.0.1:{shop.server_port}"
    print(f"Open at {address} (Ctrl+C to close)")
    webbrowser.open(address)
    try:
        shop.serve_forever()
    except KeyboardInterrupt:
        print("Closed")