import tkinter as tk
from tkinter import messagebox
import json
import os
from datetime import date, datetime

WORDS_FILE = "words.json"
STATE_FILE = "state.json"
FAVORITES_FILE = "favorites.json"
SETTINGS_FILE = "settings.json"


THEMES = {
    "Pink Blossom": {
        "window_bg": "#FDF6FB",
        "card_bg": "#FFFFFF",
        "title_fg": "#E48AB4",
        "word_fg": "#5E548E",
        "sub_fg": "#999999",
        "text_fg": "#333333",
        "muted_fg": "#888888",
        "accent_fg": "#B07BAC",
        "button1_bg": "#F8C8DC",
        "button1_fg": "#4F3B46",
        "button2_bg": "#CDB4DB",
        "button2_fg": "#3F2D4A",
        "button3_bg": "#FFDDEB",
        "button3_fg": "#5A3E4B",
        "button4_bg": "#EADCF8",
        "button4_fg": "#4C3C59",
        "footer_fg": "#C4A7B0"
    },
    "Navy Cream": {
        "window_bg": "#F8F4EA",
        "card_bg": "#FFFDF8",
        "title_fg": "#7A6A4F",
        "word_fg": "#1F2A44",
        "sub_fg": "#7D7D7D",
        "text_fg": "#2E2E2E",
        "muted_fg": "#6F6A61",
        "accent_fg": "#8C7B5A",
        "button1_bg": "#D8CBB3",
        "button1_fg": "#1F2A44",
        "button2_bg": "#1F2A44",
        "button2_fg": "#F8F4EA",
        "button3_bg": "#E8DECB",
        "button3_fg": "#1F2A44",
        "button4_bg": "#CBBFA5",
        "button4_fg": "#1F2A44",
        "footer_fg": "#9E927D"
    },
    "Black Grey": {
        "window_bg": "#1E1E1E",
        "card_bg": "#2A2A2A",
        "title_fg": "#D8D8D8",
        "word_fg": "#FFFFFF",
        "sub_fg": "#B0B0B0",
        "text_fg": "#EAEAEA",
        "muted_fg": "#A5A5A5",
        "accent_fg": "#C8C8C8",
        "button1_bg": "#4B4B4B",
        "button1_fg": "#FFFFFF",
        "button2_bg": "#6B6B6B",
        "button2_fg": "#FFFFFF",
        "button3_bg": "#5A5A5A",
        "button3_fg": "#FFFFFF",
        "button4_bg": "#7A7A7A",
        "button4_fg": "#FFFFFF",
        "footer_fg": "#9A9A9A"
    },
    "Sage Green": {
        "window_bg": "#F4F8F2",
        "card_bg": "#FFFFFF",
        "title_fg": "#6C8A6B",
        "word_fg": "#3F5C4A",
        "sub_fg": "#7C8B7C",
        "text_fg": "#2F3A31",
        "muted_fg": "#7A857B",
        "accent_fg": "#89A68B",
        "button1_bg": "#CFE3D0",
        "button1_fg": "#304635",
        "button2_bg": "#A8C5A6",
        "button2_fg": "#223426",
        "button3_bg": "#DDEDDD",
        "button3_fg": "#304635",
        "button4_bg": "#BED5BC",
        "button4_fg": "#223426",
        "footer_fg": "#97A998"
    }
}


def load_json_file(filename, default):
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default
    return default


def save_json_file(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_words():
    try:
        with open(WORDS_FILE, "r", encoding="utf-8") as f:
            words = json.load(f)
        if not isinstance(words, list) or len(words) == 0:
            raise ValueError("words.json must contain a non-empty list.")
        return words
    except Exception as e:
        messagebox.showerror("Error", f"Could not load words.json\n\n{e}")
        raise


def load_state():
    return load_json_file(STATE_FILE, {})


def save_state(state):
    save_json_file(STATE_FILE, state)


def load_favorites():
    data = load_json_file(FAVORITES_FILE, [])
    return data if isinstance(data, list) else []


def save_favorites(favorites):
    save_json_file(FAVORITES_FILE, favorites)


def load_settings():
    default_settings = {
        "theme": "Pink Blossom",
        "name": "friend"
    }
    data = load_json_file(SETTINGS_FILE, default_settings)

    if "theme" not in data or data["theme"] not in THEMES:
        data["theme"] = "Pink Blossom"

    if "name" not in data or not str(data["name"]).strip():
        data["name"] = "friend"

    return data


def save_settings(settings):
    save_json_file(SETTINGS_FILE, settings)


def update_streak(state, today_str):
    last_opened = state.get("last_opened")
    streak = state.get("streak", 0)

    if last_opened == today_str:
        return streak

    if last_opened:
        try:
            last_date = datetime.strptime(last_opened, "%Y-%m-%d").date()
            today_date = datetime.strptime(today_str, "%Y-%m-%d").date()
            diff = (today_date - last_date).days

            if diff == 1:
                streak += 1
            elif diff > 1:
                streak = 1
        except Exception:
            streak = 1
    else:
        streak = 1

    state["last_opened"] = today_str
    state["streak"] = streak
    return streak


def get_today_word(words):
    today = str(date.today())
    state = load_state()

    update_streak(state, today)

    saved_date = state.get("date")
    saved_index = state.get("index")

    if saved_date == today and isinstance(saved_index, int) and 0 <= saved_index < len(words):
        save_state(state)
        return words[saved_index], saved_index, state["streak"]

    next_index = state.get("index", -1) + 1
    if next_index >= len(words):
        next_index = 0

    state["date"] = today
    state["index"] = next_index
    save_state(state)

    return words[next_index], next_index, state["streak"]


def get_next_preview(words, current_index):
    next_index = current_index + 1
    if next_index >= len(words):
        next_index = 0
    return words[next_index], next_index


class WordApp:
    def __init__(self, root, words):
        self.root = root
        self.words = words
        self.settings = load_settings()
        self.theme_name = self.settings["theme"]
        self.theme = THEMES[self.theme_name]
        self.favorites = load_favorites()

        self.current_word, self.current_index, self.streak = get_today_word(words)
        self.displayed_word = self.current_word

        self.root.title("English Word of the Day <3")
        self.root.geometry("560x760")
        self.root.resizable(False, False)

        self.build_ui()
        self.apply_theme()
        self.display_word(self.current_word)

    def build_ui(self):
        self.main_frame = tk.Frame(self.root)
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center", width=500, height=700)

        self.greeting_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 12, "bold")
        )
        self.greeting_label.pack(pady=(20, 4))

        self.title_label = tk.Label(
            self.main_frame,
            text="✨ english word of the day <3 ✨",
            font=("Helvetica", 18, "bold")
        )
        self.title_label.pack(pady=(4, 8))

        self.streak_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 10, "bold")
        )
        self.streak_label.pack(pady=(0, 8))

        self.word_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 30, "bold")
        )
        self.word_label.pack(pady=(12, 2))

        self.type_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 11, "italic")
        )
        self.type_label.pack(pady=(0, 12))

        self.meaning_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 12),
            wraplength=420,
            justify="center"
        )
        self.meaning_label.pack(pady=(10, 10))

        self.meaning_zh_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 11),
            wraplength=420,
            justify="center"
        )
        self.meaning_zh_label.pack(pady=(0, 8))

        self.note_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 10),
            wraplength=420,
            justify="center"
        )
        self.note_label.pack(pady=(0, 8))

        self.example_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 11),
            wraplength=420,
            justify="center"
        )
        self.example_label.pack(pady=(10, 4))

        self.example_zh_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 10),
            wraplength=420,
            justify="center"
        )
        self.example_zh_label.pack(pady=(0, 10))

        self.example2_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 11),
            wraplength=420,
            justify="center"
        )
        self.example2_label.pack(pady=(4, 4))

        self.example2_zh_label = tk.Label(
            self.main_frame,
            text="",
            font=("Helvetica", 10),
            wraplength=420,
            justify="center"
        )
        self.example2_zh_label.pack(pady=(0, 12))

        self.button_row_1 = tk.Frame(self.main_frame)
        self.button_row_1.pack(pady=8)

        self.preview_btn = tk.Button(
            self.button_row_1,
            text="Preview 💌",
            command=self.preview_next,
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=14,
            pady=8
        )
        self.preview_btn.grid(row=0, column=0, padx=6)

        self.today_btn = tk.Button(
            self.button_row_1,
            text="Today 🌷",
            command=self.show_today_word,
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=14,
            pady=8
        )
        self.today_btn.grid(row=0, column=1, padx=6)

        self.save_btn = tk.Button(
            self.button_row_1,
            text="Save ☆",
            command=self.toggle_favorite,
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=14,
            pady=8
        )
        self.save_btn.grid(row=0, column=2, padx=6)

        self.button_row_2 = tk.Frame(self.main_frame)
        self.button_row_2.pack(pady=8)

        self.saved_words_btn = tk.Button(
            self.button_row_2,
            text="Saved Words",
            command=self.open_saved_words,
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=14,
            pady=8
        )
        self.saved_words_btn.grid(row=0, column=0, padx=6)

        self.theme_btn = tk.Button(
            self.button_row_2,
            text="Change Theme",
            command=self.open_theme_picker,
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=14,
            pady=8
        )
        self.theme_btn.grid(row=0, column=1, padx=6)

        self.name_btn = tk.Button(
            self.button_row_2,
            text="Change Name",
            command=self.open_name_picker,
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=14,
            pady=8
        )
        self.name_btn.grid(row=0, column=2, padx=6)

        self.footer_label = tk.Label(
            self.main_frame,
            text="see you tomorrow ♡",
            font=("Helvetica", 10)
        )
        self.footer_label.pack(side="bottom", pady=16)

    def apply_theme(self):
        self.theme = THEMES[self.theme_name]

        self.root.configure(bg=self.theme["window_bg"])
        self.main_frame.configure(bg=self.theme["card_bg"])
        self.button_row_1.configure(bg=self.theme["card_bg"])
        self.button_row_2.configure(bg=self.theme["card_bg"])

        labels_main = [
            self.greeting_label,
            self.title_label, self.streak_label, self.word_label, self.type_label,
            self.meaning_label, self.meaning_zh_label, self.note_label,
            self.example_label, self.example_zh_label,
            self.example2_label, self.example2_zh_label,
            self.footer_label
        ]

        for widget in labels_main:
            widget.configure(bg=self.theme["card_bg"])

        self.greeting_label.configure(fg=self.theme["accent_fg"])
        self.title_label.configure(fg=self.theme["title_fg"])
        self.streak_label.configure(fg=self.theme["accent_fg"])
        self.word_label.configure(fg=self.theme["word_fg"])
        self.type_label.configure(fg=self.theme["sub_fg"])
        self.meaning_label.configure(fg=self.theme["text_fg"])
        self.meaning_zh_label.configure(fg=self.theme["accent_fg"])
        self.note_label.configure(fg=self.theme["muted_fg"])
        self.example_label.configure(fg=self.theme["text_fg"])
        self.example_zh_label.configure(fg=self.theme["muted_fg"])
        self.example2_label.configure(fg=self.theme["text_fg"])
        self.example2_zh_label.configure(fg=self.theme["muted_fg"])
        self.footer_label.configure(fg=self.theme["footer_fg"])

        self.preview_btn.configure(bg=self.theme["button1_bg"], fg=self.theme["button1_fg"])
        self.today_btn.configure(bg=self.theme["button2_bg"], fg=self.theme["button2_fg"])
        self.save_btn.configure(bg=self.theme["button3_bg"], fg=self.theme["button3_fg"])
        self.saved_words_btn.configure(bg=self.theme["button4_bg"], fg=self.theme["button4_fg"])
        self.theme_btn.configure(bg=self.theme["button4_bg"], fg=self.theme["button4_fg"])
        self.name_btn.configure(bg=self.theme["button4_bg"], fg=self.theme["button4_fg"])

    def display_word(self, entry):
        self.displayed_word = entry

        word = entry.get("word", "")
        word_type = entry.get("type", "")
        meaning = entry.get("meaning", "")
        meaning_slang = entry.get("meaning_slang", "")
        meaning_extended = entry.get("meaning_extended", "")
        meaning_zh = entry.get("meaning_zh", "")
        note = entry.get("note", "")
        example = entry.get("example", "")
        example_zh = entry.get("example_zh", "")
        example2 = entry.get("example2", "") or entry.get("example_2", "")
        example2_zh = entry.get("example2_zh", "") or entry.get("example_2_zh", "")

        full_meaning = meaning
        extras = []

        if meaning_slang:
            extras.append(f"Slang: {meaning_slang}")
        if meaning_extended:
            extras.append(meaning_extended)

        if extras:
            full_meaning += "\n\n" + "\n".join(extras)

        user_name = self.settings.get("name", "friend").strip()
        self.greeting_label.config(text=f"hi {user_name} ♡")
        self.streak_label.config(text=f"🔥 streak: {self.streak} day{'s' if self.streak != 1 else ''}")
        self.word_label.config(text=word)
        self.type_label.config(text=word_type)
        self.meaning_label.config(text=full_meaning)
        self.meaning_zh_label.config(text=meaning_zh)
        self.note_label.config(text=f"Note: {note}" if note else "")
        self.example_label.config(text=f"Example: {example}" if example else "")
        self.example_zh_label.config(text=f"例句: {example_zh}" if example_zh else "")
        self.example2_label.config(text=f"Example 2: {example2}" if example2 else "")
        self.example2_zh_label.config(text=f"例句 2: {example2_zh}" if example2_zh else "")

        self.refresh_save_button()

    def preview_next(self):
        next_word, _ = get_next_preview(self.words, self.current_index)
        self.display_word(next_word)

    def show_today_word(self):
        self.current_word, self.current_index, self.streak = get_today_word(self.words)
        self.display_word(self.current_word)

    def toggle_favorite(self):
        word_name = self.displayed_word.get("word", "")
        if not word_name:
            return

        if word_name in self.favorites:
            self.favorites.remove(word_name)
        else:
            self.favorites.append(word_name)

        save_favorites(self.favorites)
        self.refresh_save_button()

    def refresh_save_button(self):
        word_name = self.displayed_word.get("word", "")
        if word_name in self.favorites:
            self.save_btn.config(text="Saved ★")
        else:
            self.save_btn.config(text="Save ☆")

    def open_saved_words(self):
        win = tk.Toplevel(self.root)
        win.title("Saved Words")
        win.geometry("380x470")
        win.configure(bg=self.theme["window_bg"])

        frame = tk.Frame(win, bg=self.theme["card_bg"])
        frame.place(relx=0.5, rely=0.5, anchor="center", width=340, height=400)

        title = tk.Label(
            frame,
            text="Saved Words ★",
            font=("Helvetica", 16, "bold"),
            bg=self.theme["card_bg"],
            fg=self.theme["title_fg"]
        )
        title.pack(pady=(16, 10))

        listbox = tk.Listbox(
            frame,
            font=("Helvetica", 11),
            bg=self.theme["card_bg"],
            fg=self.theme["text_fg"],
            width=30,
            height=12,
            relief="flat",
            highlightthickness=0,
            selectbackground=self.theme["button2_bg"],
            selectforeground=self.theme["button2_fg"]
        )
        listbox.pack(pady=8)

        for word in self.favorites:
            listbox.insert(tk.END, word)

        def open_selected():
            selection = listbox.curselection()
            if not selection:
                return
            selected_word = listbox.get(selection[0])
            for entry in self.words:
                if entry.get("word") == selected_word:
                    self.display_word(entry)
                    win.destroy()
                    break

        def unsave_selected():
            selection = listbox.curselection()
            if not selection:
                return

            selected_word = listbox.get(selection[0])
            if selected_word in self.favorites:
                self.favorites.remove(selected_word)
                save_favorites(self.favorites)

            listbox.delete(selection[0])
            self.refresh_save_button()

        open_btn = tk.Button(
            frame,
            text="Open Selected",
            command=open_selected,
            font=("Helvetica", 10, "bold"),
            bg=self.theme["button1_bg"],
            fg=self.theme["button1_fg"],
            relief="flat",
            padx=12,
            pady=7
        )
        open_btn.pack(pady=(10, 6))

        unsave_btn = tk.Button(
            frame,
            text="Unsave Selected",
            command=unsave_selected,
            font=("Helvetica", 10, "bold"),
            bg=self.theme["button3_bg"],
            fg=self.theme["button3_fg"],
            relief="flat",
            padx=12,
            pady=7
        )
        unsave_btn.pack(pady=(0, 6))

        close_btn = tk.Button(
            frame,
            text="Close",
            command=win.destroy,
            font=("Helvetica", 10, "bold"),
            bg=self.theme["button2_bg"],
            fg=self.theme["button2_fg"],
            relief="flat",
            padx=12,
            pady=7
        )
        close_btn.pack()

        if not self.favorites:
            empty = tk.Label(
                frame,
                text="No saved words yet.",
                font=("Helvetica", 10),
                bg=self.theme["card_bg"],
                fg=self.theme["muted_fg"]
            )
            empty.pack(pady=(8, 0))

    def open_theme_picker(self):
        win = tk.Toplevel(self.root)
        win.title("Choose Theme")
        win.geometry("340x340")
        win.configure(bg=self.theme["window_bg"])

        frame = tk.Frame(win, bg=self.theme["card_bg"])
        frame.place(relx=0.5, rely=0.5, anchor="center", width=290, height=280)

        title = tk.Label(
            frame,
            text="Choose a Theme 🎨",
            font=("Helvetica", 15, "bold"),
            bg=self.theme["card_bg"],
            fg=self.theme["title_fg"]
        )
        title.pack(pady=(18, 12))

        def set_theme(name):
            self.theme_name = name
            self.settings["theme"] = name
            save_settings(self.settings)
            self.apply_theme()
            win.destroy()

        for theme_name in THEMES:
            btn = tk.Button(
                frame,
                text=theme_name,
                command=lambda n=theme_name: set_theme(n),
                font=("Helvetica", 10, "bold"),
                bg=THEMES[theme_name]["button1_bg"],
                fg=THEMES[theme_name]["button1_fg"],
                relief="flat",
                padx=12,
                pady=8,
                width=18
            )
            btn.pack(pady=6)

    def open_name_picker(self):
        win = tk.Toplevel(self.root)
        win.title("Change Name")
        win.geometry("340x230")
        win.configure(bg=self.theme["window_bg"])

        frame = tk.Frame(win, bg=self.theme["card_bg"])
        frame.place(relx=0.5, rely=0.5, anchor="center", width=290, height=180)

        title = tk.Label(
            frame,
            text="Change Name ✨",
            font=("Helvetica", 15, "bold"),
            bg=self.theme["card_bg"],
            fg=self.theme["title_fg"]
        )
        title.pack(pady=(18, 10))

        entry = tk.Entry(
            frame,
            font=("Helvetica", 11),
            justify="center"
        )
        entry.pack(pady=8)
        entry.insert(0, self.settings.get("name", "friend"))

        def save_name():
            new_name = entry.get().strip()
            if not new_name:
                return
            self.settings["name"] = new_name
            save_settings(self.settings)
            self.display_word(self.displayed_word)
            win.destroy()

        save_btn = tk.Button(
            frame,
            text="Save Name",
            command=save_name,
            font=("Helvetica", 10, "bold"),
            bg=self.theme["button1_bg"],
            fg=self.theme["button1_fg"],
            relief="flat",
            padx=12,
            pady=7
        )
        save_btn.pack(pady=(10, 6))

        close_btn = tk.Button(
            frame,
            text="Close",
            command=win.destroy,
            font=("Helvetica", 10, "bold"),
            bg=self.theme["button2_bg"],
            fg=self.theme["button2_fg"],
            relief="flat",
            padx=12,
            pady=7
        )
        close_btn.pack()

def main():
    words = load_words()
    root = tk.Tk()
    app = WordApp(root, words)
    root.mainloop()


if __name__ == "__main__":
    main()