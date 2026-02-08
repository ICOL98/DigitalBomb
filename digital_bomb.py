#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数字炸弹 - 双人对战猜数字游戏
规则：两人各设4位数字，轮流猜测对方数字，位置和数字都正确才算对，先猜中者获胜
"""

import os
import sys


def clear_screen():
    """清屏（跨平台）"""
    os.system('cls' if sys.platform == 'win32' else 'clear')


def get_secret_number(player_name: str) -> str:
    """获取玩家设定的4位数字"""
    while True:
        num = input(f"{player_name}，请输入你的4位数字（对手将猜这个）：").strip()
        if len(num) != 4 or not num.isdigit():
            print("请输入恰好4位数字！")
            continue
        clear_screen()
        return num


def count_correct(guess: str, target: str) -> int:
    """计算猜测中有多少位数字和位置都正确"""
    return sum(1 for g, t in zip(guess, target) if g == t)


def get_guess(player_name: str, round_num: int) -> str:
    """获取玩家本回合的猜测"""
    while True:
        guess = input(f"{player_name} 第{round_num}回合猜测：").strip()
        if len(guess) != 4 or not guess.isdigit():
            print("请输入恰好4位数字！")
            continue
        return guess


def display_player_view(
    player_name: str,
    my_target: str,
    my_guesses: list[tuple[str, int]],
    opponent_guesses: list[tuple[str, int]],
    round_num: int,
    is_my_turn: bool,
) -> None:
    """显示单个玩家的游戏界面"""
    clear_screen()
    print(f"========== {player_name} 的视角 ==========")
    print()
    print("我的题目（对方要猜的）：", my_target)
    print()
    print("-" * 60)
    print("我的猜测记录".ljust(25) + "|" + "对方猜测记录".rjust(25))
    print("-" * 60)

    max_rows = max(len(my_guesses), len(opponent_guesses), 1)
    for i in range(max_rows):
        # 左侧：我的猜测
        if i < len(my_guesses):
            g, c = my_guesses[i]
            if c == 4:
                left = f"第{i+1}回合：{g} （恭喜你获得胜利！）"
            else:
                left = f"第{i+1}回合：{g} （正确数目：{c}）"
        else:
            left = ""

        # 右侧：对方猜测
        if i < len(opponent_guesses):
            g, c = opponent_guesses[i]
            right = f"对方猜测：{g}（正确{c}个）"
        else:
            right = ""

        print(left.ljust(35) + "|" + right.rjust(22))
    print("-" * 60)

    if is_my_turn:
        print(f"\n>>> 第{round_num}回合，轮到你猜测对方的4位数字 <<<")


def play_game():
    """主游戏逻辑"""
    print("=" * 50)
    print("      数字炸弹 - 双人对战猜数字")
    print("=" * 50)
    print("\n规则：")
    print("  - 每人设定一个4位数字作为「题目」")
    print("  - 每回合两人同时猜测对方的数字")
    print("  - 反馈「正确数目」= 数字和位置都对的数量")
    print("  - 先猜中对方4位数字者获胜！")
    print()

    # 同学A设定题目
    print("--- 同学A设定题目 ---")
    target_a = get_secret_number("同学A")
    input("同学A已设定完成，按回车继续...")
    clear_screen()

    # 同学B设定题目
    print("--- 同学B设定题目 ---")
    target_b = get_secret_number("同学B")
    input("同学B已设定完成，按回车开始游戏...")

    # 游戏状态
    guesses_a: list[tuple[str, int]] = []  # A对B的猜测：(猜测, 正确数)
    guesses_b: list[tuple[str, int]] = []  # B对A的猜测

    round_num = 1
    a_wins = False
    b_wins = False

    while not (a_wins or b_wins):
        # 同学A的回合 - 显示A的视角，A输入
        display_player_view(
            "同学A", target_a, guesses_a, guesses_b, round_num, is_my_turn=True
        )
        guess_a = get_guess("同学A", round_num)
        correct_a = count_correct(guess_a, target_b)
        guesses_a.append((guess_a, correct_a))

        if correct_a == 4:
            a_wins = True
            break

        # 同学B的回合 - 显示B的视角，B输入
        display_player_view(
            "同学B", target_b, guesses_b, guesses_a, round_num, is_my_turn=True
        )
        guess_b = get_guess("同学B", round_num)
        correct_b = count_correct(guess_b, target_a)
        guesses_b.append((guess_b, correct_b))

        if correct_b == 4:
            b_wins = True
            break

        round_num += 1

    # 游戏结束
    clear_screen()
    print("=" * 50)
    if a_wins:
        print("  🎉 同学A 获得胜利！")
        print(f"  同学A 在第{round_num}回合猜中了同学B的数字：{target_b}")
    else:
        print("  🎉 同学B 获得胜利！")
        print(f"  同学B 在第{round_num}回合猜中了同学A的数字：{target_a}")
    print("=" * 50)


if __name__ == "__main__":
    try:
        play_game()
    except KeyboardInterrupt:
        print("\n游戏已退出。")
        sys.exit(0)
