# -*- coding: utf-8 -*-
"""
《织网》本地启动器

为什么需要它：
    Chrome / Edge 对 file:// 页面一律拒绝摄像头（不是权限设置的问题，是安全策略）。
    换成 http://127.0.0.1 就是"安全上下文"，摄像头请求才会真正弹窗。

用法：
    双击 启动手势.bat，或在本目录执行  python serve.py
    浏览器会自动打开；关掉这个黑窗口即停止服务。
"""
import http.server
import os
import socket
import socketserver
import sys
import threading
import urllib.parse
import webbrowser

try:
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
FIRST_PORT = 8777


def find_page():
    """挑出要打开的主页面：优先名字里带 交互 的 html"""
    cands = []
    for name in os.listdir(ROOT):
        low = name.lower()
        if low.endswith(".html") and not name.startswith(("_", ".")):
            cands.append(name)
    if not cands:
        return None
    for name in cands:
        if "交互" in name:
            return name
    return sorted(cands, key=len)[0]


def free_port(start):
    for port in range(start, start + 24):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
            except OSError:
                continue
        return port
    raise SystemExit("找不到空闲端口")


class Handler(http.server.SimpleHTTPRequestHandler):
    # .mjs / .wasm / .task 在 Windows 注册表里没有标准 MIME。
    # 浏览器对 ES module 做严格 MIME 校验（必须 text/javascript），
    # wasm 用 application/wasm 才能走流式编译，否则 MediaPipe 起不来。
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".mjs": "text/javascript",
        ".js": "text/javascript",
        ".wasm": "application/wasm",
        ".task": "application/octet-stream",
        ".json": "application/json",
    }

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, fmt, *args):
        # 只打印出错，正常请求静默；否则每帧截图都会刷屏
        code = args[1] if len(args) > 1 else ""
        if str(code).startswith(("4", "5")):
            sys.stderr.write("  [%s] %s\n" % (code, args[0] if args else ""))


def main():
    page = find_page()
    if not page:
        raise SystemExit("这个目录里没有 .html 文件，请把 serve.py 放在《织网》网页同一目录。")

    port = free_port(FIRST_PORT)
    url = "http://127.0.0.1:%d/%s" % (port, urllib.parse.quote(page))
    socketserver.TCPServer.allow_reuse_address = True

    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", port), Handler)
    httpd.daemon_threads = True

    print("=" * 58)
    print("  织网 · 本地服务已启动")
    print("  地址：" + url)
    print()
    print("  浏览器会自动打开。如果没有，请手动把上面这行")
    print("  复制到 Chrome / Edge 的地址栏。")
    print()
    print("  摄像头授权弹窗出现时，选「允许」。")
    print("  关掉这个窗口就停止服务。")
    print("=" * 58)

    threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
