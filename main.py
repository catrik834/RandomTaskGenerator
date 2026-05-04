import json
import os
import random
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

HISTORY_FILE = "task_history.json"
TASKS_FILE = "tasks.json"
TASK_TYPES = ["Учёба", "Спорт", "Работа"]


class RandomTaskGeneratorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Random Task Generator")
        self.root.geometry("980x640")

        self.tasks = [
            {"text": "Прочитать статью по Python", "type": "Учёба"},
            {"text": "Сделать 30 минут кардио", "type": "Спорт"},
            {"text": "Разобрать рабочую почту", "type": "Работа"},
            {"text": "Повторить основы алгоритмов", "type": "Учёба"},
            {"text": "Сделать разминку 15 минут", "type": "Спорт"},
            {"text": "Подготовить план на день", "type": "Работа"},
        ]
        self.history = []

        self.current_task_var = tk.StringVar(value="Случайная задача: -")
        self.filter_type_var = tk.StringVar(value="Все")
        self.new_task_var = tk.StringVar()
        self.new_task_type_var = tk.StringVar(value=TASK_TYPES[0])

        self._build_ui()
        self.load_tasks()
        self.load_history(show_message=False)

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill="both", expand=True)

        top = ttk.LabelFrame(main, text="Генерация задач", padding=10)
        top.pack(fill="x")

        ttk.Button(top, text="Сгенерировать задачу", command=self.generate_task).grid(row=0, column=0, padx=4, pady=4, sticky="w")

        ttk.Label(top, text="Фильтр по типу:").grid(row=0, column=1, padx=4, pady=4, sticky="e")
        filter_combo = ttk.Combobox(
            top,
            textvariable=self.filter_type_var,
            values=["Все"] + TASK_TYPES,
            state="readonly",
            width=18,
        )
        filter_combo.grid(row=0, column=2, padx=4, pady=4, sticky="w")
        filter_combo.bind("<<ComboboxSelected>>", lambda _: self.apply_filter())

        ttk.Button(top, text="Сброс фильтра", command=self.reset_filter).grid(row=0, column=3, padx=4, pady=4, sticky="w")

        ttk.Label(main, textvariable=self.current_task_var, font=("Arial", 13, "bold")).pack(anchor="w", pady=(12, 8))

        add_frame = ttk.LabelFrame(main, text="Добавить новую задачу", padding=10)
        add_frame.pack(fill="x")

        ttk.Label(add_frame, text="Текст задачи:").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        ttk.Entry(add_frame, textvariable=self.new_task_var, width=50).grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(add_frame, text="Тип:").grid(row=0, column=2, padx=4, pady=4, sticky="w")
        ttk.Combobox(add_frame, textvariable=self.new_task_type_var, values=TASK_TYPES, state="readonly", width=16).grid(
            row=0, column=3, padx=4, pady=4
        )

        ttk.Button(add_frame, text="Добавить задачу", command=self.add_task).grid(row=0, column=4, padx=8, pady=4)

        table_wrap = ttk.LabelFrame(main, text="История сгенерированных задач", padding=10)
        table_wrap.pack(fill="both", expand=True, pady=(10, 0))

        columns = ("datetime", "type", "task")
        self.tree = ttk.Treeview(table_wrap, columns=columns, show="headings", height=16)
        self.tree.heading("datetime", text="Дата/время")
        self.tree.heading("type", text="Тип")
        self.tree.heading("task", text="Задача")

        self.tree.column("datetime", width=180)
        self.tree.column("type", width=130, anchor="center")
        self.tree.column("task", width=560)

        scrollbar = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        controls = ttk.Frame(main)
        controls.pack(fill="x", pady=(10, 0))

        ttk.Button(controls, text="Сохранить историю", command=self.save_history).pack(side="left", padx=4)
        ttk.Button(controls, text="Загрузить историю", command=self.load_history).pack(side="left", padx=4)
        ttk.Button(controls, text="Сохранить список задач", command=self.save_tasks).pack(side="left", padx=4)
        ttk.Button(controls, text="Загрузить список задач", command=self.load_tasks_button).pack(side="left", padx=4)
        ttk.Button(controls, text="Очистить историю", command=self.clear_history).pack(side="left", padx=4)

    def _tasks_for_filter(self):
        selected_type = self.filter_type_var.get()
        if selected_type == "Все":
            return self.tasks
        return [task for task in self.tasks if task["type"] == selected_type]

    def generate_task(self):
        pool = self._tasks_for_filter()
        if not pool:
            messagebox.showwarning("Внимание", "Нет задач для выбранного типа фильтра.")
            return

        task = random.choice(pool)
        self.current_task_var.set(f"Случайная задача: {task['text']} ({task['type']})")

        self.history.insert(
            0,
            {
                "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "type": task["type"],
                "task": task["text"],
            },
        )
        self._render_history()

    def add_task(self):
        text = self.new_task_var.get().strip()
        task_type = self.new_task_type_var.get().strip()

        if not text:
            messagebox.showerror("Ошибка", "При добавлении новой задачи строка не должна быть пустой.")
            return

        if task_type not in TASK_TYPES:
            messagebox.showerror("Ошибка", "Некорректный тип задачи.")
            return

        self.tasks.append({"text": text, "type": task_type})
        self.new_task_var.set("")
        messagebox.showinfo("Успех", "Новая задача добавлена.")

    def apply_filter(self):
        selected_type = self.filter_type_var.get()
        if selected_type != "Все" and selected_type not in TASK_TYPES:
            messagebox.showerror("Ошибка", "Некорректный тип фильтра.")
            self.filter_type_var.set("Все")

    def reset_filter(self):
        self.filter_type_var.set("Все")

    def _render_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in self.history:
            self.tree.insert("", "end", values=(row["datetime"], row["type"], row["task"]))

    def save_history(self):
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Успех", f"История сохранена в {os.path.abspath(HISTORY_FILE)}")
        except OSError as err:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю: {err}")

    def load_history(self, show_message=True):
        if not os.path.exists(HISTORY_FILE):
            self.history = []
            self._render_history()
            if show_message:
                messagebox.showwarning("Внимание", "Файл task_history.json не найден.")
            return

        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                raise ValueError("Некорректный формат task_history.json")

            validated = []
            for row in data:
                if not isinstance(row, dict):
                    continue

                dt = str(row.get("datetime", "")).strip()
                task_type = str(row.get("type", "")).strip()
                task_text = str(row.get("task", "")).strip()

                if dt and task_type in TASK_TYPES and task_text:
                    validated.append({"datetime": dt, "type": task_type, "task": task_text})

            self.history = validated
            self._render_history()
            if show_message:
                messagebox.showinfo("Успех", "История загружена.")
        except (OSError, json.JSONDecodeError, ValueError) as err:
            messagebox.showerror("Ошибка", f"Не удалось загрузить историю: {err}")

    def clear_history(self):
        self.history = []
        self._render_history()

    def save_tasks(self):
        try:
            with open(TASKS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Успех", f"Список задач сохранён в {os.path.abspath(TASKS_FILE)}")
        except OSError as err:
            messagebox.showerror("Ошибка", f"Не удалось сохранить список задач: {err}")

    def load_tasks_button(self):
        self.load_tasks(show_message=True)

    def load_tasks(self, show_message=False):
        if not os.path.exists(TASKS_FILE):
            if show_message:
                messagebox.showwarning("Внимание", "Файл tasks.json не найден. Используется встроенный список.")
            return

        try:
            with open(TASKS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                raise ValueError("Некорректный формат tasks.json")

            validated = []
            for row in data:
                if not isinstance(row, dict):
                    continue
                text = str(row.get("text", "")).strip()
                task_type = str(row.get("type", "")).strip()
                if text and task_type in TASK_TYPES:
                    validated.append({"text": text, "type": task_type})

            if validated:
                self.tasks = validated
                if show_message:
                    messagebox.showinfo("Успех", "Список задач загружен.")
            elif show_message:
                messagebox.showwarning("Внимание", "В tasks.json нет корректных записей.")
        except (OSError, json.JSONDecodeError, ValueError) as err:
            messagebox.showerror("Ошибка", f"Не удалось загрузить список задач: {err}")


if __name__ == "__main__":
    root = tk.Tk()
    app = RandomTaskGeneratorApp(root)
    root.mainloop()
