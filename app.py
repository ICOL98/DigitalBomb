#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数字炸弹 - WebSocket 服务端
支持创建房间、加入房间、双设备对战
"""

import random
import string
from flask import Flask, send_from_directory, request
from flask_socketio import SocketIO, join_room, emit

app = Flask(__name__, static_folder=".", static_url_path="")
app.config["SECRET_KEY"] = "digital-bomb-secret"
socketio = SocketIO(app, cors_allowed_origins="*")

# 房间: room_id -> { player_a: {...}, player_b: {...}, ... }
rooms: dict = {}


def gen_room_id():
    """生成 6 位房间号"""
    while True:
        rid = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if rid not in rooms:
            return rid


def count_correct(guess: str, target: str) -> int:
    return sum(1 for g, t in zip(guess, target) if g == t)


def get_room_state(room_id: str, for_player: str):
    """返回某玩家视角的游戏状态"""
    r = rooms.get(room_id)
    if not r:
        return None
    is_a = for_player == "A"
    pb = r.get("player_b")
    return {
        "phase": r["phase"],
        "roomId": room_id,
        "playerId": for_player,
        "playerName": r["player_a"]["name"] if is_a else (pb["name"] if pb else ""),
        "opponentName": (pb["name"] if pb else "等待中...") if is_a else r["player_a"]["name"],
        "myTarget": r["target_a"] if is_a else r["target_b"],
        "myGuesses": r["guesses_a"] if is_a else r["guesses_b"],
        "opponentGuesses": r["guesses_b"] if is_a else r["guesses_a"],
        "round": r["round"],
        "currentTurn": r["current_turn"],
        "winner": r.get("winner"),
    }


@socketio.on("connect")
def on_connect():
    pass


@socketio.on("disconnect")
def on_disconnect():
    pass


@socketio.on("create_room")
def on_create_room(data):
    name = (data.get("name") or "").strip() or "玩家1"
    room_id = gen_room_id()
    rooms[room_id] = {
        "player_a": {"name": name, "sid": request.sid},
        "player_b": None,
        "target_a": "",
        "target_b": "",
        "guesses_a": [],
        "guesses_b": [],
        "round": 1,
        "current_turn": "A",
        "phase": "waiting",
        "winner": None,
    }
    join_room(room_id)
    emit("room_created", {"roomId": room_id, "playerId": "A", "playerName": name})
    emit("game_state", get_room_state(room_id, "A"))


@socketio.on("join_room")
def on_join_room(data):
    room_id = (data.get("roomId") or "").strip().upper()
    name = (data.get("name") or "").strip() or "玩家2"

    if room_id not in rooms:
        emit("error", {"message": "房间不存在"})
        return
    r = rooms[room_id]
    if r["player_b"] is not None:
        emit("error", {"message": "房间已满"})
        return
    if r["phase"] != "waiting":
        emit("error", {"message": "游戏已开始"})
        return

    r["player_b"] = {"name": name, "sid": request.sid}
    r["phase"] = "setup_a"
    join_room(room_id)

    emit("room_joined", {"roomId": room_id, "playerId": "B", "playerName": name})
    emit("game_state", get_room_state(room_id, "B"))
    emit("game_state", get_room_state(room_id, "A"), room=r["player_a"]["sid"])


@socketio.on("set_target")
def on_set_target(data):
    room_id = data.get("roomId")
    player_id = data.get("playerId")
    target = (data.get("target") or "").strip()

    if room_id not in rooms or len(target) != 4 or not target.isdigit():
        emit("error", {"message": "无效输入"})
        return

    r = rooms[room_id]
    if player_id == "A":
        r["target_a"] = target
        if r["phase"] == "setup_a":
            r["phase"] = "setup_b"
        emit("game_state", get_room_state(room_id, "A"))
        if r["player_b"]:
            emit("game_state", get_room_state(room_id, "B"), room=r["player_b"]["sid"])
    else:
        r["target_b"] = target
        if r["phase"] == "setup_b":
            r["phase"] = "playing"
            r["current_turn"] = "A"
        emit("game_state", get_room_state(room_id, "B"))
        emit("game_state", get_room_state(room_id, "A"), room=r["player_a"]["sid"])


@socketio.on("submit_guess")
def on_submit_guess(data):
    room_id = data.get("roomId")
    player_id = data.get("playerId")
    guess = (data.get("guess") or "").strip()

    if room_id not in rooms or len(guess) != 4 or not guess.isdigit():
        emit("error", {"message": "请输入4位数字"})
        return

    r = rooms[room_id]
    if r["phase"] != "playing" or r["current_turn"] != player_id:
        emit("error", {"message": "还未轮到你"})
        return

    target = r["target_b"] if player_id == "A" else r["target_a"]
    correct = count_correct(guess, target)

    if player_id == "A":
        r["guesses_a"].append({"guess": guess, "correct": correct})
        if correct == 4:
            r["winner"] = "A"
            r["phase"] = "ended"
        else:
            r["current_turn"] = "B"
    else:
        r["guesses_b"].append({"guess": guess, "correct": correct})
        if correct == 4:
            r["winner"] = "B"
            r["phase"] = "ended"
        else:
            r["current_turn"] = "A"
            r["round"] += 1

    emit("game_state", get_room_state(room_id, "A"), room=r["player_a"]["sid"])
    emit("game_state", get_room_state(room_id, "B"), room=r["player_b"]["sid"])


@socketio.on("rematch")
def on_rematch(data):
    """再来一局：重置游戏状态，保持房间和玩家"""
    room_id = data.get("roomId")
    if room_id not in rooms:
        emit("error", {"message": "房间不存在"})
        return
    r = rooms[room_id]
    if r["phase"] != "ended":
        return
    # 重置游戏数据，保留玩家
    r["target_a"] = ""
    r["target_b"] = ""
    r["guesses_a"] = []
    r["guesses_b"] = []
    r["round"] = 1
    r["current_turn"] = "A"
    r["winner"] = None
    r["phase"] = "setup_a"
    emit("game_state", get_room_state(room_id, "A"), room=r["player_a"]["sid"])
    emit("game_state", get_room_state(room_id, "B"), room=r["player_b"]["sid"])


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


if __name__ == "__main__":
    print("数字炸弹 服务器启动: http://localhost:5000")
    print("两台设备访问同一地址即可对战")
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
