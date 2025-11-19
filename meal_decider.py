#!/usr/bin/env python3
"""
Daily Meal Decider
------------------
一个简单的小程序，帮你在纠结吃什么的时候随机做决定。
"""

from __future__ import annotations

import argparse
import datetime as dt
import random
from pathlib import Path
from typing import Iterable, List, Sequence


DEFAULT_MEALS = [
    "番茄炒蛋",
    "麻婆豆腐",
    "宫保鸡丁",
    "牛肉面",
    "咖喱饭",
    "沙拉套餐",
    "寿司便当",
    "烤鸡胸配蔬菜",
    "酸辣粉",
    "披萨",
]


def ensure_meal_list(candidates: Iterable[str]) -> List[str]:
    meals = [item.strip() for item in candidates if item.strip()]
    unique = []
    seen = set()
    for meal in meals:
        if meal not in seen:
            seen.add(meal)
            unique.append(meal)
    if not unique:
        raise ValueError("候选菜品列表为空，请提供至少一个菜品。")
    return unique


def read_meals_from_file(path: Path) -> List[str]:
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {path}")
    content = path.read_text(encoding="utf-8").splitlines()
    return ensure_meal_list(
        line for line in content if line.strip() and not line.strip().startswith("#")
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="随机决定今天吃什么。")
    parser.add_argument(
        "--meals",
        nargs="+",
        help="直接在命令行指定候选菜品，例如: --meals 拉面 米线 汉堡",
    )
    parser.add_argument(
        "--meals-file",
        type=Path,
        help="从文本文件加载候选菜品，每行一个，支持 # 开头的注释。",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=1,
        help="一次性给出几个建议，默认 1 个。",
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="指定随机种子，便于复现结果。",
    )
    parser.add_argument(
        "--history",
        type=Path,
        help="可选：追加写入一个历史文件，记录每天的选择。",
    )
    return parser.parse_args()


def select_meals(meals: Sequence[str], count: int, seed: int | None = None) -> List[str]:
    if count <= 0:
        raise ValueError("count 必须是正整数。")
    rng = random.Random(seed)
    if count >= len(meals):
        # 允许 count >= len，改为随机打乱
        shuffled = list(meals)
        rng.shuffle(shuffled)
        return shuffled
    return rng.sample(meals, k=count)


def append_history(history_path: Path, chosen: Sequence[str]) -> None:
    history_path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"{timestamp} -> {', '.join(chosen)}\n"]
    with history_path.open("a", encoding="utf-8") as file:
        file.writelines(lines)


def main() -> None:
    args = parse_args()
    if args.meals and args.meals_file:
        raise ValueError("请从 --meals 或 --meals-file 中任选其一，而不是同时使用。")

    if args.meals:
        meals = ensure_meal_list(args.meals)
    elif args.meals_file:
        meals = read_meals_from_file(args.meals_file)
    else:
        meals = DEFAULT_MEALS

    chosen = select_meals(meals, count=args.count, seed=args.seed)

    print("今天吃这个吧：")
    for index, meal in enumerate(chosen, 1):
        print(f"{index}. {meal}")

    if args.history:
        append_history(args.history, chosen)


if __name__ == "__main__":
    main()
