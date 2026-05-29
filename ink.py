#!/usr/bin/env python3
import argparse
import json
import os
from datetime import datetime, date, timedelta
from collections import defaultdict

DATA_FILE = os.path.expanduser("~/.ink_practice.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"copybooks": [], "practices": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def positive_int(value):
    try:
        ivalue = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value} 不是有效的整数")
    if ivalue <= 0:
        raise argparse.ArgumentTypeError("必须是正整数")
    return ivalue


def non_negative_int(value):
    try:
        ivalue = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value} 不是有效的整数")
    if ivalue < 0:
        raise argparse.ArgumentTypeError("不能是负数")
    return ivalue


def cmd_add_copy(args):
    data = load_data()
    existing = next((c for c in data["copybooks"] if c["name"] == args.name), None)
    if existing:
        print(f"字帖「{args.name}」已存在")
        return
    copybook = {
        "name": args.name,
        "dynasty": args.dynasty,
        "style": args.style,
        "created_at": date.today().isoformat()
    }
    data["copybooks"].append(copybook)
    save_data(data)
    print(f"已录入字帖：{args.name}（{args.dynasty}·{args.style}）")


def cmd_practice(args):
    data = load_data()
    existing = next((c for c in data["copybooks"] if c["name"] == args.name), None)
    if not existing:
        print(f"字帖「{args.name}」不存在，请先使用 add-copy 录入")
        return
    practice = {
        "copybook": args.name,
        "date": date.today().isoformat(),
        "minutes": args.minutes,
        "ink_ml": args.ink_ml,
        "notes": args.notes or ""
    }
    data["practices"].append(practice)
    save_data(data)
    print(f"已记录练习：{args.name}，{args.minutes}分钟，用墨{args.ink_ml}ml")
    if args.notes:
        print(f"备注：{args.notes}")


def cmd_monthly(args):
    data = load_data()
    year, month = map(int, args.month.split("-"))
    month_start = date(year, month, 1)
    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)
    month_end = next_month - timedelta(days=1)

    total_minutes = 0
    total_ink = 0
    practice_days = set()

    for p in data["practices"]:
        p_date = datetime.strptime(p["date"], "%Y-%m-%d").date()
        if month_start <= p_date <= month_end:
            total_minutes += p["minutes"]
            total_ink += p["ink_ml"]
            practice_days.add(p_date)

    hours = total_minutes // 60
    mins = total_minutes % 60

    print(f"=== {args.month} 练习汇总 ===")
    print(f"练习天数：{len(practice_days)} 天")
    print(f"总时长：{hours}小时{mins}分钟")
    print(f"总用墨：{total_ink} ml")


def cmd_leaderboard(args):
    data = load_data()
    stats = defaultdict(int)
    for p in data["practices"]:
        stats[p["copybook"]] += p["minutes"]

    if not stats:
        print("暂无练习记录")
        return

    ranked = sorted(stats.items(), key=lambda x: x[1], reverse=True)

    print("=== 字帖练习时长排行 ===")
    for i, (name, mins) in enumerate(ranked, 1):
        hours = mins // 60
        m = mins % 60
        print(f"{i}. {name}: {hours}小时{m}分钟")


def cmd_streak(args):
    data = load_data()
    if not data["practices"]:
        print("还没有练习记录")
        return

    practice_days = set()
    for p in data["practices"]:
        d = datetime.strptime(p["date"], "%Y-%m-%d").date()
        practice_days.add(d)

    today = date.today()
    streak = 0
    check_day = today

    if check_day in practice_days:
        while check_day in practice_days:
            streak += 1
            check_day -= timedelta(days=1)
        print(f"当前连续练习：{streak} 天")
    else:
        check_day = today - timedelta(days=1)
        while check_day in practice_days:
            streak += 1
            check_day -= timedelta(days=1)
        if streak == 0:
            print("今天还没练习，开始动笔吧！")
        else:
            print(f"当前连续练习：{streak} 天（今日待续）")


def main():
    parser = argparse.ArgumentParser(description="书法临帖进度追踪工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add = subparsers.add_parser("add-copy", help="录入字帖")
    p_add.add_argument("name", help="字帖名称")
    p_add.add_argument("--dynasty", required=True, help="朝代")
    p_add.add_argument("--style", required=True, help="字体风格（如楷书、行书）")

    p_practice = subparsers.add_parser("practice", help="记录练习")
    p_practice.add_argument("name", help="字帖名称")
    p_practice.add_argument("--minutes", type=positive_int, required=True, help="练习时长（分钟，必须为正整数）")
    p_practice.add_argument("--ink-ml", type=non_negative_int, required=True, help="用墨量（ml，可为0表示临空）")
    p_practice.add_argument("--notes", help="练习备注")

    p_monthly = subparsers.add_parser("monthly", help="月度汇总")
    p_monthly.add_argument("--month", required=True, help="月份，格式 YYYY-MM")

    subparsers.add_parser("leaderboard", help="字帖排行")
    subparsers.add_parser("streak", help="连续练习天数")

    args = parser.parse_args()

    if args.command == "add-copy":
        cmd_add_copy(args)
    elif args.command == "practice":
        cmd_practice(args)
    elif args.command == "monthly":
        cmd_monthly(args)
    elif args.command == "leaderboard":
        cmd_leaderboard(args)
    elif args.command == "streak":
        cmd_streak(args)


if __name__ == "__main__":
    main()
