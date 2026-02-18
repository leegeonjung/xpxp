import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import json
import os
from datetime import datetime

SAVE_FILE = "weekly_ui_log.json"
LEVELS = [0, 40, 90, 150, 220, 300, 390]

# ------------------ 데이터 ------------------

def load_data():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data():
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)

def today():
    return datetime.now().strftime("%Y-%m-%d")

def ensure_today():
    if today() not in data:
        data[today()] = {"운동": 0, "공부": 0, "독서": 0}

def total_xp():
    total = 0
    for day in data.values():
        total += day["운동"] + day["공부"] + day["독서"]
    return total

def get_level(xp):
    level = 1
    for threshold in LEVELS:
        if xp >= threshold:
            level += 1
    return level - 1

def next_level_threshold(xp):
    for threshold in LEVELS:
        if xp < threshold:
            return threshold
    return LEVELS[-1]

# ------------------ 기능 ------------------

def add_xp(stat, amount):
    global current_level
    ensure_today()
    data[today()][stat] += amount
    save_data()

    new_total = total_xp()
    new_level = get_level(new_total)

    if new_level > current_level:
        level_up_animation(new_level)

    update_ui()

def add_study():
    try:
        hours = float(study_entry.get())
        add_xp("공부", hours * 5)
        study_entry.delete(0, tk.END)
    except:
        messagebox.showerror("오류", "숫자를 입력해")

def add_reading():
    try:
        hours = float(read_entry.get())
        add_xp("독서", hours * 5)
        read_entry.delete(0, tk.END)
    except:
        messagebox.showerror("오류", "숫자를 입력해")

def reset_week():
    global data, current_level
    if messagebox.askyesno("리셋", "주간 데이터를 리셋할까?"):
        data = {}
        current_level = 1
        save_data()
        update_ui()

def level_up_animation(level):
    popup = tk.Toplevel(root)
    popup.title("LEVEL UP!")
    popup.geometry("300x150")

    label = tk.Label(popup, text=f"🎉 LEVEL UP!\nLv.{level}", font=("Arial", 18))
    label.pack(expand=True)

    popup.after(1500, popup.destroy)

def update_ui():
    global current_level

    ensure_today()
    today_data = data[today()]
    total = total_xp()
    level = get_level(total)
    current_level = level

    today_label.config(
        text=f"📅 오늘\n운동: {today_data['운동']} | 공부: {today_data['공부']} | 독서: {today_data['독서']}"
    )

    total_label.config(text=f"🔥 총 XP: {total}")
    level_label.config(text=f"🏆 레벨: Lv.{level}")

    # 게이지 계산
    next_threshold = next_level_threshold(total)
    prev_threshold = 0
    for t in LEVELS:
        if total >= t:
            prev_threshold = t

    progress = total - prev_threshold
    required = next_threshold - prev_threshold if next_threshold != prev_threshold else 1

    progress_bar["maximum"] = required
    progress_bar["value"] = progress

# ------------------ UI ------------------

data = load_data()
current_level = get_level(total_xp())

root = tk.Tk()
root.title("건중 RPG")
root.geometry("420x550")
root.configure(bg="#1e1e1e")

title = tk.Label(root, text="🎮 SELF GROWTH RPG", font=("Arial", 16), bg="#1e1e1e", fg="white")
title.pack(pady=10)

today_label = tk.Label(root, text="", bg="#1e1e1e", fg="white")
today_label.pack(pady=10)

total_label = tk.Label(root, text="", font=("Arial", 12), bg="#1e1e1e", fg="white")
total_label.pack()

level_label = tk.Label(root, text="", font=("Arial", 14), bg="#1e1e1e", fg="#00ffcc")
level_label.pack(pady=5)

progress_bar = ttk.Progressbar(root, length=300)
progress_bar.pack(pady=10)

# 버튼 스타일
button_style = {"bg": "#333333", "fg": "white", "width": 20}

tk.Button(root, text="등산 +10XP", command=lambda: add_xp("운동", 10), **button_style).pack(pady=3)
tk.Button(root, text="러닝 +10XP", command=lambda: add_xp("운동", 10), **button_style).pack(pady=3)
tk.Button(root, text="푸쉬업 +5XP", command=lambda: add_xp("운동", 5), **button_style).pack(pady=3)

tk.Label(root, text="공부 시간 입력", bg="#1e1e1e", fg="white").pack()
study_entry = tk.Entry(root)
study_entry.pack()
tk.Button(root, text="공부 XP 추가", command=add_study, **button_style).pack(pady=5)

tk.Label(root, text="독서 시간 입력", bg="#1e1e1e", fg="white").pack()
read_entry = tk.Entry(root)
read_entry.pack()
tk.Button(root, text="독서 XP 추가", command=add_reading, **button_style).pack(pady=5)

tk.Button(root, text="🔄 주간 리셋", command=reset_week, bg="#550000", fg="white", width=20).pack(pady=20)

update_ui()
root.mainloop()
