#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动入口 - 运行 app.py（Flask-SocketIO 在线对战服务）
"""

import webbrowser
from app import app, socketio

if __name__ == "__main__":
    print("数字炸弹 已启动：http://localhost:5000")
    print("两台设备访问同一地址即可对战")
    webbrowser.open("http://localhost:5000")
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
