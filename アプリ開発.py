import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
import json
import os

DATA_FILE = "oshikatsu_data.json"

DEFAULT_DATA = {
    "setup_done": False,
    "theme_color": "#ff4d8d",
    "current_group": "すべて",
    "user_profile": {
        "name": "",
        "age": "",
        "bio": ""
    },
    "groups": [],
    "members": [],  # [{"group": str, "name": str, "color": str}]
    "goods": []     # [{"id": int, "group": str, "oshi": str, "series": str, "category": str, "name": str, "status": str, "count": int}]
}

PRESET_COLORS = ["#ff4d8d", "#e63946", "#3a86ff", "#2ec4b6", "#ffbe0b", "#8338ec", "#ff7b00", "#2b2d42"]


class OshikatsuApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("推し活グッズ管理アプリ")
        self.root.geometry("820x680")
        self.root.minsize(720, 580)

        self.data = self.load_data()
        self.setup_styles()

        # メインコンテナ
        self.main_container = tk.Frame(self.root, bg="#f4f6f9")
        self.main_container.pack(fill="both", expand=True)

        if not self.data.get("setup_done") and not self.data.get("groups") and not self.data.get("goods"):
            self.show_onboarding(is_extra_group=False)
        else:
            self.show_main_app()

    # ==================== データ読み書き ====================
    def load_data(self) -> dict:
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    merged = DEFAULT_DATA.copy()
                    merged.update(loaded)
                    return merged
            except Exception:
                pass
        return json.loads(json.dumps(DEFAULT_DATA))

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def setup_styles(self):
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except Exception:
            pass
        self.update_theme_styles()

    def update_theme_styles(self):
        theme = self.data.get("theme_color", "#ff4d8d")
        self.style.configure("Theme.Horizontal.TProgressbar", troughcolor="#e9ecef", background=theme, thickness=14)
        self.style.configure("TNotebook", background="#f4f6f9", borderwidth=0)
        self.style.configure("TNotebook.Tab", padding=[16, 8], font=("Meiryo", 10, "bold"))
        self.style.map("TNotebook.Tab", background=[("selected", theme)], foreground=[("selected", "white")])

    def get_member_color(self, oshi_name: str, group_name: str = None) -> str:
        if not oshi_name or oshi_name == "グループ全体":
            return self.data.get("theme_color", "#ff4d8d")
        for m in self.data.get("members", []):
            if m.get("name") == oshi_name:
                if not group_name or group_name == "すべて" or m.get("group") == group_name:
                    return m.get("color", self.data.get("theme_color", "#ff4d8d"))
        return self.data.get("theme_color", "#ff4d8d")

    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    # ==================== 初期設定ウィザード（4ステップ） ====================
    def show_onboarding(self, is_extra_group: bool = False):
        self.clear_container()
        self.ob_step = 2 if is_extra_group else 1
        self.ob_user_name = tk.StringVar(value=self.data["user_profile"].get("name", ""))
        self.ob_user_age = tk.StringVar(value=self.data["user_profile"].get("age", ""))
        self.ob_group_name = tk.StringVar(value="")
        self.ob_use_members = tk.BooleanVar(value=True)
        self.ob_member_rows = []  # [(name_var, color_var, frame)]
        self.ob_theme_color = tk.StringVar(value=self.data.get("theme_color", "#ff4d8d"))

        wrapper = tk.Frame(self.main_container, bg="#fff5f8")
        wrapper.pack(fill="both", expand=True)

        self.ob_card = tk.Frame(wrapper, bg="white", bd=1, relief="solid", padx=32, pady=28)
        self.ob_card.place(relx=0.5, rely=0.5, anchor="center", width=520, height=540)

        self.render_ob_step()

    def render_ob_step(self):
        for w in self.ob_card.winfo_children():
            w.destroy()

        theme = self.ob_theme_color.get()

        # ステップインジケーター
        ind_frame = tk.Frame(self.ob_card, bg="white")
        ind_frame.pack(pady=(0, 18))
        for i in range(1, 5):
            color = theme if i <= self.ob_step else "#e0e0e0"
            tk.Frame(ind_frame, bg=color, width=42, height=6).pack(side="left", padx=4)

        content = tk.Frame(self.ob_card, bg="white")
        content.pack(fill="both", expand=True)

        if self.ob_step == 1:
            tk.Label(content, text="👋 ようこそ！", font=("Meiryo", 15, "bold"), bg="white", fg="#333").pack(pady=(0, 6))
            tk.Label(content, text="まずはあなた自身のことを教えてください。
（後から「設定」タブでいつでも変更できます）",
                     font=("Meiryo", 9), bg="white", fg="#777").pack(pady=(0, 20))

            tk.Label(content, text="あなたの名前（ニックネーム）", font=("Meiryo", 9, "bold"), bg="white", fg="#555").pack(anchor="w")
            tk.Entry(content, textvariable=self.ob_user_name, font=("Meiryo", 11), relief="solid", bd=1).pack(fill="x", pady=(4, 14), ipady=5)

            tk.Label(content, text="年齢（任意）", font=("Meiryo", 9, "bold"), bg="white", fg="#555").pack(anchor="w")
            tk.Entry(content, textvariable=self.ob_user_age, font=("Meiryo", 11), relief="solid", bd=1).pack(fill="x", pady=(4, 14), ipady=5)

            btn_frame = tk.Frame(self.ob_card, bg="white")
            btn_frame.pack(fill="x", pady=(10, 0))
            tk.Button(btn_frame, text="次へ進む →", bg=theme, fg="white", font=("Meiryo", 10, "bold"),
                      relief="flat", pady=10, command=lambda: self.go_ob_step(2)).pack(fill="x")

        elif self.ob_step == 2:
            tk.Label(content, text="✨ 応援しているグループは？", font=("Meiryo", 15, "bold"), bg="white", fg="#333").pack(pady=(0, 6))
            tk.Label(content, text="推し活を記録したいグループ名
（またはバンド名・作品名）を入力してください。",
                     font=("Meiryo", 9), bg="white", fg="#777").pack(pady=(0, 20))

            tk.Label(content, text="グループ・作品名（必須）", font=("Meiryo", 9, "bold"), bg="white", fg="#555").pack(anchor="w")
            tk.Entry(content, textvariable=self.ob_group_name, font=("Meiryo", 11), relief="solid", bd=1).pack(fill="x", pady=(4, 14), ipady=6)

            btn_frame = tk.Frame(self.ob_card, bg="white")
            btn_frame.pack(fill="x", pady=(10, 0))
            tk.Button(btn_frame, text="← 戻る", bg="#f0f0f0", fg="#555", font=("Meiryo", 10, "bold"),
                      relief="flat", pady=10, width=10, command=lambda: self.go_ob_step(1)).pack(side="left", padx=(0, 8))
            tk.Button(btn_frame, text="次へ進む →", bg=theme, fg="white", font=("Meiryo", 10, "bold"),
                      relief="flat", pady=10, command=lambda: self.go_ob_step(3)).pack(side="left", fill="x", expand=True)

        elif self.ob_step == 3:
            tk.Label(content, text="💖 メンバーとメンカラを登録", font=("Meiryo", 14, "bold"), bg="white", fg="#333").pack(pady=(0, 4))
            tk.Label(content, text="メンバー名とメンカラを何人分でも登録できます。", font=("Meiryo", 9), bg="white", fg="#777").pack(pady=(0, 10))

            radio_frame = tk.Frame(content, bg="white")
            radio_frame.pack(fill="x", pady=(0, 8))
            tk.Radiobutton(radio_frame, text="🙋‍♂️ メンバーを登録する（メンカラも選択）", variable=self.ob_use_members, value=True,
                           bg="white", font=("Meiryo", 9, "bold"), command=self.toggle_ob_member_area).pack(anchor="w")
            tk.Radiobutton(radio_frame, text="🎸 スキップする（グループ全体でグッズを管理）", variable=self.ob_use_members, value=False,
                           bg="white", font=("Meiryo", 9), command=self.toggle_ob_member_area).pack(anchor="w")

            self.ob_member_area = tk.Frame(content, bg="#f9fafb", bd=1, relief="solid", padx=8, pady=8)
            self.ob_member_area.pack(fill="both", expand=True)

            # スクロール可能なメンバー入力エリア
            canvas = tk.Canvas(self.ob_member_area, bg="#f9fafb", highlightthickness=0, height=160)
            scrollbar = ttk.Scrollbar(self.ob_member_area, orient="vertical", command=canvas.yview)
            self.ob_rows_container = tk.Frame(canvas, bg="#f9fafb")

            self.ob_rows_container.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            canvas.create_window((0, 0), window=self.ob_rows_container, anchor="nw", width=410)
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            # 既存の入力行を再描画、なければ1行追加
            old_rows = [(n.get(), c.get()) for n, c, _ in self.ob_member_rows]
            self.ob_member_rows.clear()
            if old_rows:
                for name_val, col_val in old_rows:
                    self.add_ob_member_row(name_val, col_val)
            else:
                self.add_ob_member_row()

            tk.Button(content, text="＋ メンバー入力欄を追加する", bg="#eef1f5", fg="#333",
                      font=("Meiryo", 9, "bold"), relief="flat", pady=5,
                      command=self.add_ob_member_row).pack(fill="x", pady=(6, 0))

            self.toggle_ob_member_area()

            btn_frame = tk.Frame(self.ob_card, bg="white")
            btn_frame.pack(fill="x", pady=(10, 0))
            tk.Button(btn_frame, text="← 戻る", bg="#f0f0f0", fg="#555", font=("Meiryo", 10, "bold"),
                      relief="flat", pady=10, width=10, command=lambda: self.go_ob_step(2)).pack(side="left", padx=(0, 8))
            tk.Button(btn_frame, text="次へ進む →", bg=theme, fg="white", font=("Meiryo", 10, "bold"),
                      relief="flat", pady=10, command=lambda: self.go_ob_step(4)).pack(side="left", fill="x", expand=True)

        elif self.ob_step == 4:
            tk.Label(content, text="🎨 テーマカラーを選ぼう", font=("Meiryo", 15, "bold"), bg="white", fg="#333").pack(pady=(0, 6))
            tk.Label(content, text="アプリの基本カラーを選んでください。
※メンバーを選んだときは自動でそのメンカラに切り替わります！",
                     font=("Meiryo", 9), bg="white", fg="#777").pack(pady=(0, 18))

            palette_frame = tk.Frame(content, bg="white")
            palette_frame.pack(pady=10)
            for idx, col in enumerate(PRESET_COLORS):
                btn = tk.Button(palette_frame, bg=col, width=5, height=2, relief="raised", bd=2,
                                command=lambda c=col: self.select_ob_theme(c))
                btn.grid(row=idx // 4, column=idx % 4, padx=8, pady=8)

            tk.Button(content, text="🎨 カスタムカラーを細かく選ぶ", bg="#f4f6f9", fg="#333",
                      font=("Meiryo", 9), relief="solid", bd=1, pady=6,
                      command=self.pick_ob_custom_color).pack(pady=10)

            btn_frame = tk.Frame(self.ob_card, bg="white")
            btn_frame.pack(fill="x", pady=(10, 0))
            tk.Button(btn_frame, text="← 戻る", bg="#f0f0f0", fg="#555", font=("Meiryo", 10, "bold"),
                      relief="flat", pady=10, width=10, command=lambda: self.go_ob_step(3)).pack(side="left", padx=(0, 8))
            tk.Button(btn_frame, text="✨ アプリを始める！", bg=theme, fg="white", font=("Meiryo", 10, "bold"),
                      relief="flat", pady=10, command=self.finish_onboarding).pack(side="left", fill="x", expand=True)

    def toggle_ob_member_area(self):
        state = "normal" if self.ob_use_members.get() else "disabled"
        for child in self.ob_rows_container.winfo_children():
            for w in child.winfo_children():
                try:
                    w.configure(state=state)
                except Exception:
                    pass

    def add_ob_member_row(self, default_name: str = "", default_color: str = None):
        idx = len(self.ob_member_rows)
        col = default_color or PRESET_COLORS[idx % len(PRESET_COLORS)]
        name_var = tk.StringVar(value=default_name)
        color_var = tk.StringVar(value=col)

        row_frame = tk.Frame(self.ob_rows_container, bg="#f9fafb")
        row_frame.pack(fill="x", pady=3)

        entry = tk.Entry(row_frame, textvariable=name_var, font=("Meiryo", 10), relief="solid", bd=1)
        entry.pack(side="left", fill="x", expand=True, ipady=3, padx=(0, 6))

        color_btn = tk.Button(row_frame, bg=col, width=3, relief="solid", bd=1)
        color_btn.configure(command=lambda cv=color_var, cb=color_btn: self.pick_row_color(cv, cb))
        color_btn.pack(side="left", padx=(0, 6))

        del_btn = tk.Button(row_frame, text="✕", bg="#eeeeee", fg="#666", relief="flat", width=3,
                            command=lambda rf=row_frame, nv=name_var, cv=color_var: self.remove_ob_member_row(rf, nv, cv))
        del_btn.pack(side="left")

        self.ob_member_rows.append((name_var, color_var, row_frame))

    def remove_ob_member_row(self, row_frame, name_var, color_var):
        if len(self.ob_member_rows) > 1:
            self.ob_member_rows = [r for r in self.ob_member_rows if r[2] != row_frame]
            row_frame.destroy()
        else:
            name_var.set("")

    def pick_row_color(self, color_var: tk.StringVar, btn: tk.Button):
        chosen = colorchooser.askcolor(color=color_var.get(), title="メンカラを選択")[1]
        if chosen:
            color_var.set(chosen)
            btn.configure(bg=chosen)

    def select_ob_theme(self, color: str):
        self.ob_theme_color.set(color)
        self.render_ob_step()

    def pick_ob_custom_color(self):
        chosen = colorchooser.askcolor(color=self.ob_theme_color.get(), title="テーマカラーを選択")[1]
        if chosen:
            self.select_ob_theme(chosen)

    def go_ob_step(self, step: int):
        if step == 3 and not self.ob_group_name.get().strip():
            messagebox.showwarning("入力確認", "グループ名（または作品名）を入力してください！")
            return
        self.ob_step = step
        self.render_ob_step()

    def finish_onboarding(self):
        u_name = self.ob_user_name.get().strip()
        u_age = self.ob_user_age.get().strip()
        if u_name:
            self.data["user_profile"]["name"] = u_name
        if u_age:
            self.data["user_profile"]["age"] = u_age

        g_name = self.ob_group_name.get().strip()
        if g_name:
            if g_name not in self.data["groups"]:
                self.data["groups"].append(g_name)

            if self.ob_use_members.get():
                for name_var, color_var, _ in self.ob_member_rows:
                    m_name = name_var.get().strip()
                    m_col = color_var.get()
                    if m_name:
                        existing = next((m for m in self.data["members"] if m["group"] == g_name and m["name"] == m_name), None)
                        if existing:
                            existing["color"] = m_col
                        else:
                            self.data["members"].append({"group": g_name, "name": m_name, "color": m_col})

            self.data["current_group"] = g_name

        self.data["theme_color"] = self.ob_theme_color.get()
        self.data["setup_done"] = True
        self.save_data()
        self.update_theme_styles()
        self.show_main_app()

    # ==================== メインアプリ画面 ====================
    def show_main_app(self):
        self.clear_container()
        theme = self.data.get("theme_color", "#ff4d8d")

        # 上部ヘッダー
        header = tk.Frame(self.main_container, bg=theme, padx=16, pady=10)
        header.pack(fill="x")

        tk.Label(header, text="✨ グループ:", bg=theme, fg="white", font=("Meiryo", 10, "bold")).pack(side="left")

        all_groups = ["すべて"] + self.get_all_groups()
        if self.data.get("current_group") not in all_groups:
            self.data["current_group"] = "すべて"

        self.group_var = tk.StringVar(value=self.data["current_group"])
        group_combo = ttk.Combobox(header, textvariable=self.group_var, values=all_groups, state="readonly", width=18, font=("Meiryo", 10))
        group_combo.pack(side="left", padx=6)
        group_combo.bind("<<ComboboxSelected>>", self.on_group_change)

        tk.Button(header, text="＋ グループ追加", bg="white", fg=theme, font=("Meiryo", 9, "bold"),
                  relief="flat", padx=8, pady=2, command=lambda: self.show_onboarding(is_extra_group=True)).pack(side="left", padx=4)

        # 右側テーマ色ボタン
        tk.Button(header, text="🎨 テーマ色", bg="white", fg="#333", font=("Meiryo", 9),
                  relief="flat", padx=8, pady=2, command=self.change_main_theme).pack(side="right")

        # タブ切り替え（Notebook）
        self.notebook = ttk.Notebook(self.main_container)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=10)

        self.tab_home = tk.Frame(self.notebook, bg="#f4f6f9")
        self.tab_oshi = tk.Frame(self.notebook, bg="#f4f6f9")
        self.tab_goods = tk.Frame(self.notebook, bg="#f4f6f9")
        self.tab_settings = tk.Frame(self.notebook, bg="#f4f6f9")

        self.notebook.add(self.tab_home, text=" 📊 記録 ")
        self.notebook.add(self.tab_oshi, text=" 💖 推し一覧 ")
        self.notebook.add(self.tab_goods, text=" 📦 グッズ一覧 ")
        self.notebook.add(self.tab_settings, text=" ⚙️ 設定 ")

        self.render_all_tabs()

    def get_all_groups(self) -> list:
        groups = list(self.data.get("groups", []))
        for m in self.data.get("members", []):
            if m.get("group") and m["group"] not in groups:
                groups.append(m["group"])
        for g in self.data.get("goods", []):
            if g.get("group") and g["group"] != "グループ未設定" and g["group"] not in groups:
                groups.append(g["group"])
        return groups

    def on_group_change(self, event=None):
        self.data["current_group"] = self.group_var.get()
        self.save_data()
        self.render_all_tabs()

    def change_main_theme(self):
        chosen = colorchooser.askcolor(color=self.data.get("theme_color", "#ff4d8d"), title="テーマカラーを選択")[1]
        if chosen:
            self.data["theme_color"] = chosen
            self.save_data()
            self.update_theme_styles()
            self.show_main_app()

    def get_scoped_goods(self) -> list:
        cur = self.data.get("current_group", "すべて")
        if cur == "すべて":
            return self.data.get("goods", [])
        return [g for g in self.data.get("goods", []) if g.get("group") == cur]

    def render_all_tabs(self):
        self.render_home_tab()
        self.render_oshi_tab()
        self.render_goods_tab()
        self.render_settings_tab()

    # ==================== 1. 記録（ホーム）タブ ====================
    def render_home_tab(self):
        for w in self.tab_home.winfo_children():
            w.destroy()

        theme = self.data.get("theme_color", "#ff4d8d")
        prof = self.data.get("user_profile", {})
        u_name = prof.get("name") or "ゲスト"
        u_age = f"（{prof['age']}歳）" if prof.get("age") else ""
        u_bio = prof.get("bio") or "「⚙️ 設定」タブからプロフィールや一言メモを編集できます"

        # プロフィールバナー
        banner = tk.Frame(self.tab_home, bg="white", bd=1, relief="solid", padx=14, pady=10)
        banner.pack(fill="x", pady=(6, 12))
        tk.Label(banner, text=f"👤 {u_name}{u_age} の推し活手帳", font=("Meiryo", 11, "bold"), bg="white", fg="#333").pack(anchor="w")
        tk.Label(banner, text=u_bio, font=("Meiryo", 9), bg="white", fg="#777").pack(anchor="w", pady=(2, 0))

        scoped = self.get_scoped_goods()
        total_types = len(scoped)
        owned_types = len([g for g in scoped if g.get("status") == "owned" or g.get("count", 0) > 0])
        total_qty = sum(g.get("count", 0) for g in scoped)
        percent = 0 if total_types == 0 else round((owned_types / total_types) * 100)

        # 数値カード3列
        stats_frame = tk.Frame(self.tab_home, bg="#f4f6f9")
        stats_frame.pack(fill="x", pady=(0, 12))
        for i, (num, label) in enumerate([
            (f"{total_types}種", "登録グッズ種類"),
            (f"{owned_types}種", "所持済み種類"),
            (f"{total_qty}個", "総所持個数")
        ]):
            box = tk.Frame(stats_frame, bg="white", bd=1, relief="solid", pady=12)
            box.grid(row=0, column=i, sticky="nsew", padx=4)
            stats_frame.columnconfigure(i, weight=1)
            tk.Label(box, text=num, font=("Meiryo", 15, "bold"), bg="white", fg=theme).pack()
            tk.Label(box, text=label, font=("Meiryo", 9), bg="white", fg="#777").pack()

        # 全体達成率バー
        prog_card = tk.Frame(self.tab_home, bg="white", bd=1, relief="solid", padx=16, pady=14)
        prog_card.pack(fill="x", pady=(0, 12))
        top_row = tk.Frame(prog_card, bg="white")
        top_row.pack(fill="x", pady=(0, 6))
        tk.Label(top_row, text=f"📊 コレクション達成率（{self.data.get('current_group', 'すべて')}）",
                 font=("Meiryo", 10, "bold"), bg="white").pack(side="left")
        tk.Label(top_row, text=f"{owned_types} / {total_types} 種 ({percent}%)",
                 font=("Meiryo", 11, "bold"), bg="white", fg=theme).pack(side="right")

        pb = ttk.Progressbar(prog_card, style="Theme.Horizontal.TProgressbar", maximum=100, value=percent)
        pb.pack(fill="x")

        # ツアー別達成状況
        series_card = tk.Frame(self.tab_home, bg="white", bd=1, relief="solid", padx=16, pady=14)
        series_card.pack(fill="both", expand=True)
        tk.Label(series_card, text="🎪 ツアー・イベント別の達成状況", font=("Meiryo", 10, "bold"), bg="white").pack(anchor="w", pady=(0, 8))

        series_names = list(dict.fromkeys([g.get("series") or "シリーズ未設定" for g in scoped]))
        if not series_names:
            tk.Label(series_card, text="まだデータがありません。「📦 グッズ一覧」タブから登録してみましょう！",
                     font=("Meiryo", 9), bg="white", fg="#777").pack(anchor="w")
        else:
            for s_name in series_names:
                items = [g for g in scoped if (g.get("series") or "シリーズ未設定") == s_name]
                own = len([g for g in items if g.get("status") == "owned" or g.get("count", 0) > 0])
                pct = round((own / len(items)) * 100)
                row = tk.Frame(series_card, bg="white")
                row.pack(fill="x", pady=4)
                tk.Label(row, text=f"・{s_name}", font=("Meiryo", 9, "bold"), bg="white").pack(side="left")
                tk.Label(row, text=f"{own}/{len(items)}種 ({pct}%)", font=("Meiryo", 9, "bold"), bg="white", fg=theme).pack(side="right")

    # ==================== 2. 推し一覧タブ ====================
    def render_oshi_tab(self):
        for w in self.tab_oshi.winfo_children():
            w.destroy()

        cur_group = self.data.get("current_group", "すべて")

        # 新規メンバー＋メンカラ追加バー
        add_bar = tk.Frame(self.tab_oshi, bg="white", bd=1, relief="solid", padx=12, pady=10)
        add_bar.pack(fill="x", pady=(6, 12))

        tk.Label(add_bar, text="新規メンバー:", bg="white", font=("Meiryo", 9, "bold")).pack(side="left")
        new_name_var = tk.StringVar()
        new_color_var = tk.StringVar(value=PRESET_COLORS[len(self.data["members"]) % len(PRESET_COLORS)])

        tk.Entry(add_bar, textvariable=new_name_var, font=("Meiryo", 10), width=22, relief="solid", bd=1).pack(side="left", padx=6, ipady=3)
        col_btn = tk.Button(add_bar, bg=new_color_var.get(), width=3, relief="solid", bd=1)
        col_btn.configure(command=lambda: self.pick_row_color(new_color_var, col_btn))
        col_btn.pack(side="left", padx=4)

        def add_member_direct():
            name = new_name_var.get().strip()
            if not name:
                return
            target_g = cur_group if cur_group != "すべて" else (self.data["groups"][0] if self.data["groups"] else "グループ未設定")
            existing = next((m for m in self.data["members"] if m["group"] == target_g and m["name"] == name), None)
            if existing:
                existing["color"] = new_color_var.get()
            else:
                self.data["members"].append({"group": target_g, "name": name, "color": new_color_var.get()})
            self.save_data()
            self.render_all_tabs()

        tk.Button(add_bar, text="＋ 追加", bg=self.data.get("theme_color", "#ff4d8d"), fg="white",
                  font=("Meiryo", 9, "bold"), relief="flat", padx=12, pady=4, command=add_member_direct).pack(side="left", padx=6)

        # メンバーカード一覧
        scoped_goods = self.get_scoped_goods()
        pre_members = [m["name"] for m in self.data.get("members", []) if cur_group == "すべて" or m.get("group") == cur_group]
        goods_members = [g.get("oshi") for g in scoped_goods if g.get("oshi") and g.get("oshi") != "グループ全体"]
        unique_oshis = list(dict.fromkeys(pre_members + goods_members))

        if not unique_oshis:
            tk.Label(self.tab_oshi, text="個別メンバーはまだ登録されていません。
上の欄からメンバー名とメンカラを追加できます！",
                     bg="#f4f6f9", fg="#777", font=("Meiryo", 10)).pack(pady=30)
            return

        grid_frame = tk.Frame(self.tab_oshi, bg="#f4f6f9")
        grid_frame.pack(fill="both", expand=True)

        for idx, oshi in enumerate(unique_oshis):
            items = [g for g in scoped_goods if g.get("oshi") == oshi]
            own = len([g for g in items if g.get("status") == "owned" or g.get("count", 0) > 0])
            qty = sum(g.get("count", 0) for g in items)
            pct = 0 if not items else round((own / len(items)) * 100)
            m_col = self.get_member_color(oshi, cur_group)

            card = tk.Frame(grid_frame, bg="white", bd=1, relief="solid", padx=14, pady=12)
            card.grid(row=idx // 2, column=idx % 2, sticky="nsew", padx=6, pady=6)
            grid_frame.columnconfigure(idx % 2, weight=1)

            # 上部メンカラ帯
            tk.Frame(card, bg=m_col, height=5).pack(fill="x", pady=(0, 8))

            top = tk.Frame(card, bg="white")
            top.pack(fill="x")
            tk.Label(top, text=f"✨ {oshi}", font=("Meiryo", 11, "bold"), bg="white", fg="#333").pack(side="left")
            tk.Label(top, text="●", font=("Meiryo", 12), bg="white", fg=m_col).pack(side="right")

            tk.Label(card, text=f"所持: {own}/{len(items)}種 (計{qty}個)   達成率: {pct}%",
                     font=("Meiryo", 9), bg="white", fg="#666").pack(anchor="w", pady=(6, 6))

            def jump_to_oshi(o=oshi, c=m_col):
                self.data["theme_color"] = c
                self.save_data()
                self.update_theme_styles()
                self.filter_oshi_var.set(o)
                self.notebook.select(self.tab_goods)
                self.refresh_goods_tree()

            tk.Button(card, text="この推しのグッズを見る →", bg=m_col, fg="white",
                      font=("Meiryo", 8, "bold"), relief="flat", pady=4, command=jump_to_oshi).pack(fill="x")

    # ==================== 3. グッズ一覧タブ ====================
    def render_goods_tab(self):
        for w in self.tab_goods.winfo_children():
            w.destroy()

        theme = self.data.get("theme_color", "#ff4d8d")
        cur_group = self.data.get("current_group", "すべて")

        # 追加フォーム
        form_card = tk.LabelFrame(self.tab_goods, text=" ＋ 新しいグッズを登録 ", bg="white", fg=theme,
                                  font=("Meiryo", 10, "bold"), padx=12, pady=10)
        form_card.pack(fill="x", pady=(6, 10))

        row1 = tk.Frame(form_card, bg="white")
        row1.pack(fill="x", pady=3)

        tk.Label(row1, text="グループ:", bg="white", font=("Meiryo", 9)).pack(side="left")
        g_var = tk.StringVar(value="" if cur_group == "すべて" else cur_group)
        ttk.Combobox(row1, textvariable=g_var, values=self.get_all_groups(), width=15).pack(side="left", padx=(4, 10))

        tk.Label(row1, text="推し:", bg="white", font=("Meiryo", 9)).pack(side="left")
        o_var = tk.StringVar()
        member_names = list(dict.fromkeys([m["name"] for m in self.data.get("members", [])]))
        ttk.Combobox(row1, textvariable=o_var, values=member_names, width=14).pack(side="left", padx=(4, 10))

        tk.Label(row1, text="ツアー:", bg="white", font=("Meiryo", 9)).pack(side="left")
        s_var = tk.StringVar()
        series_list = list(dict.fromkeys([g.get("series") for g in self.data.get("goods", []) if g.get("series")]))
        ttk.Combobox(row1, textvariable=s_var, values=series_list, width=16).pack(side="left", padx=4)

        row2 = tk.Frame(form_card, bg="white")
        row2.pack(fill="x", pady=4)

        tk.Label(row2, text="種類:", bg="white", font=("Meiryo", 9)).pack(side="left")
        cat_var = tk.StringVar(value="缶バッジ")
        ttk.Combobox(row2, textvariable=cat_var,
                     values=["缶バッジ", "トレカ・チェキ", "アクスタ", "ぬいぐるみ", "うちわ・ペンラ", "紙類", "その他"],
                     width=13).pack(side="left", padx=(4, 10))

        tk.Label(row2, text="グッズ名:", bg="white", font=("Meiryo", 9)).pack(side="left")
        name_var = tk.StringVar()
        tk.Entry(row2, textvariable=name_var, width=20, relief="solid", bd=1).pack(side="left", padx=(4, 10), ipady=2)

        tk.Label(row2, text="状態:", bg="white", font=("Meiryo", 9)).pack(side="left")
        status_var = tk.StringVar(value="未所持")
        ttk.Combobox(row2, textvariable=status_var, values=["未所持", "所持済み", "交換求", "譲渡・出可"],
                     state="readonly", width=10).pack(side="left", padx=(4, 8))

        tk.Label(row2, text="個数:", bg="white", font=("Meiryo", 9)).pack(side="left")
        count_var = tk.IntVar(value=0)
        tk.Spinbox(row2, from_=0, to=999, textvariable=count_var, width=4).pack(side="left", padx=4)

        def add_goods_item():
            g_name = name_var.get().strip()
            if not g_name:
                messagebox.showwarning("入力確認", "グッズ名を入力してください！")
                return
            grp = g_var.get().strip() or (cur_group if cur_group != "すべて" else "グループ未設定")
            oshi = o_var.get().strip() or "グループ全体"
            ser = s_var.get().strip() or "シリーズ未設定"
            cat = cat_var.get().strip() or "その他"
            st_map = {"未所持": "unowned", "所持済み": "owned", "交換求": "trade", "譲渡・出可": "give"}
            st = st_map.get(status_var.get(), "unowned")
            cnt = count_var.get()
            if st == "owned" and cnt == 0:
                cnt = 1

            if grp != "グループ未設定" and grp not in self.data["groups"]:
                self.data["groups"].append(grp)

            new_id = max([g.get("id", 0) for g in self.data["goods"]], default=0) + 1
            self.data["goods"].insert(0, {
                "id": new_id,
                "group": grp,
                "oshi": oshi,
                "series": ser,
                "category": cat,
                "name": g_name,
                "status": st,
                "count": cnt
            })
            self.save_data()
            name_var.set("")
            count_var.set(0)
            self.render_all_tabs()

        tk.Button(form_card, text="＋ リストに追加する", bg=theme, fg="white", font=("Meiryo", 9, "bold"),
                  relief="flat", pady=5, command=add_goods_item).pack(fill="x", pady=(4, 0))

        # 絞り込みバー
        filter_bar = tk.Frame(self.tab_goods, bg="white", bd=1, relief="solid", padx=10, pady=8)
        filter_bar.pack(fill="x", pady=(0, 8))

        scoped = self.get_scoped_goods()
        oshis = ["全員"] + list(dict.fromkeys([g.get("oshi") or "グループ全体" for g in scoped]))
        series_opts = ["すべて"] + list(dict.fromkeys([g.get("series") or "シリーズ未設定" for g in scoped]))
        cats = ["すべて"] + list(dict.fromkeys([g.get("category") or "その他" for g in scoped]))

        if not hasattr(self, "filter_oshi_var"):
            self.filter_oshi_var = tk.StringVar(value="全員")
        if self.filter_oshi_var.get() not in oshis:
            self.filter_oshi_var.set("全員")

        self.filter_series_var = tk.StringVar(value="すべて")
        self.filter_cat_var = tk.StringVar(value="すべて")
        self.filter_status_var = tk.StringVar(value="すべて")

        tk.Label(filter_bar, text="推し:", bg="white", font=("Meiryo", 8, "bold")).pack(side="left")
        cb_o = ttk.Combobox(filter_bar, textvariable=self.filter_oshi_var, values=oshis, state="readonly", width=11)
        cb_o.pack(side="left", padx=(2, 8))
        cb_o.bind("<<ComboboxSelected>>", lambda e: self.refresh_goods_tree())

        tk.Label(filter_bar, text="ツアー:", bg="white", font=("Meiryo", 8, "bold")).pack(side="left")
        cb_s = ttk.Combobox(filter_bar, textvariable=self.filter_series_var, values=series_opts, state="readonly", width=13)
        cb_s.pack(side="left", padx=(2, 8))
        cb_s.bind("<<ComboboxSelected>>", lambda e: self.refresh_goods_tree())

        tk.Label(filter_bar, text="種類:", bg="white", font=("Meiryo", 8, "bold")).pack(side="left")
        cb_c = ttk.Combobox(filter_bar, textvariable=self.filter_cat_var, values=cats, state="readonly", width=10)
        cb_c.pack(side="left", padx=(2, 8))
        cb_c.bind("<<ComboboxSelected>>", lambda e: self.refresh_goods_tree())

        tk.Label(filter_bar, text="状態:", bg="white", font=("Meiryo", 8, "bold")).pack(side="left")
        cb_st = ttk.Combobox(filter_bar, textvariable=self.filter_status_var,
                             values=["すべて", "未所持", "所持済み", "交換求", "譲渡・出可"], state="readonly", width=10)
        cb_st.pack(side="left", padx=2)
        cb_st.bind("<<ComboboxSelected>>", lambda e: self.refresh_goods_tree())

        # グッズ一覧テーブル（Treeview）
        tree_frame = tk.Frame(self.tab_goods, bg="white")
        tree_frame.pack(fill="both", expand=True)

        columns = ("id", "group", "oshi", "series", "category", "name", "status", "count")
        self.goods_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=11)
        self.goods_tree.heading("id", text="ID")
        self.goods_tree.heading("group", text="グループ")
        self.goods_tree.heading("oshi", text="推し")
        self.goods_tree.heading("series", text="ツアー・イベント")
        self.goods_tree.heading("category", text="種類")
        self.goods_tree.heading("name", text="グッズ名")
        self.goods_tree.heading("status", text="状態")
        self.goods_tree.heading("count", text="所持数")

        self.goods_tree.column("id", width=35, anchor="center")
        self.goods_tree.column("group", width=95)
        self.goods_tree.column("oshi", width=85)
        self.goods_tree.column("series", width=120)
        self.goods_tree.column("category", width=80)
        self.goods_tree.column("name", width=150)
        self.goods_tree.column("status", width=80, anchor="center")
        self.goods_tree.column("count", width=55, anchor="center")

        self.goods_tree.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.goods_tree.yview)
        self.goods_tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")

        # 操作ボタンバー
        action_bar = tk.Frame(self.tab_goods, bg="#f4f6f9", pady=6)
        action_bar.pack(fill="x")

        tk.Button(action_bar, text="✅ 所持済みにする", bg=theme, fg="white", font=("Meiryo", 9, "bold"),
                  relief="flat", padx=10, pady=4, command=lambda: self.update_selected_goods("owned")).pack(side="left", padx=(0, 6))
        tk.Button(action_bar, text="＋1個", bg="white", fg="#333", font=("Meiryo", 9),
                  relief="solid", bd=1, padx=8, pady=3, command=lambda: self.change_selected_count(1)).pack(side="left", padx=(0, 6))
        tk.Button(action_bar, text="－1個", bg="white", fg="#333", font=("Meiryo", 9),
                  relief="solid", bd=1, padx=8, pady=3, command=lambda: self.change_selected_count(-1)).pack(side="left", padx=(0, 6))
        tk.Button(action_bar, text="🔄 交換求", bg="white", fg="#333", font=("Meiryo", 9),
                  relief="solid", bd=1, padx=8, pady=3, command=lambda: self.update_selected_goods("trade")).pack(side="left", padx=(0, 6))
        tk.Button(action_bar, text="🎁 譲渡可", bg="white", fg="#333", font=("Meiryo", 9),
                  relief="solid", bd=1, padx=8, pady=3, command=lambda: self.update_selected_goods("give")).pack(side="left", padx=(0, 6))
        tk.Button(action_bar, text="🗑 削除", bg="#ffe3e6", fg="#dc3545", font=("Meiryo", 9),
                  relief="flat", padx=10, pady=4, command=self.delete_selected_goods).pack(side="right")

        self.refresh_goods_tree()

    def refresh_goods_tree(self):
        for item in self.goods_tree.get_children():
            self.goods_tree.delete(item)

        scoped = self.get_scoped_goods()
        f_oshi = self.filter_oshi_var.get()
        f_series = self.filter_series_var.get()
        f_cat = self.filter_cat_var.get()
        f_status = self.filter_status_var.get()

        st_rev = {"unowned": "未所持", "owned": "所持済み", "trade": "交換求", "give": "譲渡・出可"}

        for g in scoped:
            if f_oshi != "全員" and (g.get("oshi") or "グループ全体") != f_oshi:
                continue
            if f_series != "すべて" and (g.get("series") or "シリーズ未設定") != f_series:
                continue
            if f_cat != "すべて" and (g.get("category") or "その他") != f_cat:
                continue
            st_jp = st_rev.get(g.get("status", "unowned"), "未所持")
            if f_status != "すべて" and st_jp != f_status:
                continue

            self.goods_tree.insert("", "end", values=(
                g.get("id"),
                g.get("group", ""),
                g.get("oshi", ""),
                g.get("series", ""),
                g.get("category", ""),
                g.get("name", ""),
                st_jp,
                f"{g.get('count', 0)}個"
            ))

    def get_selected_goods_id(self):
        sel = self.goods_tree.selection()
        if not sel:
            messagebox.showinfo("選択確認", "一覧から対象のグッズを選択してください。")
            return None
        return self.goods_tree.item(sel[0])["values"][0]

    def update_selected_goods(self, new_status: str):
        gid = self.get_selected_goods_id()
        if gid is None:
            return
        for g in self.data["goods"]:
            if g.get("id") == gid:
                g["status"] = new_status
                if new_status == "owned" and g.get("count", 0) == 0:
                    g["count"] = 1
                break
        self.save_data()
        self.render_all_tabs()

    def change_selected_count(self, delta: int):
        gid = self.get_selected_goods_id()
        if gid is None:
            return
        for g in self.data["goods"]:
            if g.get("id") == gid:
                g["count"] = max(0, g.get("count", 0) + delta)
                if g["count"] > 0 and g.get("status") == "unowned":
                    g["status"] = "owned"
                break
        self.save_data()
        self.render_all_tabs()

    def delete_selected_goods(self):
        gid = self.get_selected_goods_id()
        if gid is None:
            return
        if messagebox.askyesno("削除確認", "選択したグッズをリストから削除しますか？"):
            self.data["goods"] = [g for g in self.data["goods"] if g.get("id") != gid]
            self.save_data()
            self.render_all_tabs()

    # ==================== 4. 設定（マイページ）タブ ====================
    def render_settings_tab(self):
        for w in self.tab_settings.winfo_children():
            w.destroy()

        theme = self.data.get("theme_color", "#ff4d8d")
        prof = self.data.get("user_profile", {})

        prof_card = tk.LabelFrame(self.tab_settings, text=" 👤 あなたのプロフィール ", bg="white", fg=theme,
                                  font=("Meiryo", 10, "bold"), padx=16, pady=12)
        prof_card.pack(fill="x", pady=(6, 12))

        name_var = tk.StringVar(value=prof.get("name", ""))
        age_var = tk.StringVar(value=prof.get("age", ""))
        bio_var = tk.StringVar(value=prof.get("bio", ""))

        r1 = tk.Frame(prof_card, bg="white")
        r1.pack(fill="x", pady=4)
        tk.Label(r1, text="名前（ニックネーム）:", bg="white", font=("Meiryo", 9), width=18, anchor="w").pack(side="left")
        tk.Entry(r1, textvariable=name_var, font=("Meiryo", 10), relief="solid", bd=1).pack(side="left", fill="x", expand=True, ipady=3)

        r2 = tk.Frame(prof_card, bg="white")
        r2.pack(fill="x", pady=4)
        tk.Label(r2, text="年齢（任意）:", bg="white", font=("Meiryo", 9), width=18, anchor="w").pack(side="left")
        tk.Entry(r2, textvariable=age_var, font=("Meiryo", 10), relief="solid", bd=1).pack(side="left", fill="x", expand=True, ipady=3)

        r3 = tk.Frame(prof_card, bg="white")
        r3.pack(fill="x", pady=4)
        tk.Label(r3, text="一言メモ・自己紹介:", bg="white", font=("Meiryo", 9), width=18, anchor="w").pack(side="left")
        tk.Entry(r3, textvariable=bio_var, font=("Meiryo", 10), relief="solid", bd=1).pack(side="left", fill="x", expand=True, ipady=3)

        def save_prof():
            self.data["user_profile"] = {
                "name": name_var.get().strip(),
                "age": age_var.get().strip(),
                "bio": bio_var.get().strip()
            }
            self.save_data()
            messagebox.showinfo("保存完了", "プロフィールを保存しました！")
            self.render_home_tab()

        tk.Button(prof_card, text="プロフィールを保存する", bg=theme, fg="white", font=("Meiryo", 9, "bold"),
                  relief="flat", pady=6, command=save_prof).pack(fill="x", pady=(8, 0))

        # アプリ管理・初期化カード
        sys_card = tk.LabelFrame(self.tab_settings, text=" 🛠 アプリ設定・データ管理 ", bg="white", fg="#333",
                                 font=("Meiryo", 10, "bold"), padx=16, pady=12)
        sys_card.pack(fill="x", pady=(0, 12))

        tk.Button(sys_card, text="🔄 最初の初期設定画面からやり直す", bg="#f4f6f9", fg="#333",
                  font=("Meiryo", 9, "bold"), relief="solid", bd=1, pady=7,
                  command=lambda: self.show_onboarding(is_extra_group=False)).pack(fill="x", pady=(0, 8))

        def reset_all():
            if messagebox.askyesno("初期化確認", "本当にすべてのデータを消去して初期化しますか？"):
                self.data = json.loads(json.dumps(DEFAULT_DATA))
                self.save_data()
                self.update_theme_styles()
                self.show_onboarding(is_extra_group=False)

        tk.Button(sys_card, text="🗑 すべてのデータを消去して初期化する", bg="#fff5f5", fg="#dc3545",
                  font=("Meiryo", 9, "bold"), relief="solid", bd=1, pady=7,
                  command=reset_all).pack(fill="x")


if __name__ == "__main__":
    root = tk.Tk()
    app = OshikatsuApp(root)
    root.mainloop()