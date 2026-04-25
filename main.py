import tkinter as tk
from tkinter import messagebox
import random
import json
import os

# --- 1. Список предопределённых задач ---
DEFAULT_TASKS = [
    {"name": "Прочитать статью", "type": "учёба"},
    {"name": "Сделать зарядку", "type": "спорт"},
    {"name": "Написать отчёт", "type": "работа"},
    {"name": "Посмотреть лекцию", "type": "учёба"},
    {"name": "Сходить на пробежку", "type": "спорт"},
    {"name": "Подготовить презентацию", "type": "работа"},
]

# --- 2. Класс основного приложения ---
class TaskGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор случайных задач")
        self.root.geometry("500x500")
        self.root.resizable(False, False)

        # Список всех доступных задач (изначальные + добавленные пользователем)
        self.all_tasks = DEFAULT_TASKS.copy()

        # Список для хранения истории (в формате строк для отображения)
        self.history_data = []

        # --- Создание виджетов ---
        # Кнопка генерации
        self.generate_btn = tk.Button(root, text="🎲 Сгенерировать задачу", 
                                     command=self.generate_task, font=("Arial", 12))
        self.generate_btn.pack(pady=10, fill=tk.X)

        # Список истории
        self.history_frame = tk.Frame(root)
        self.history_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        self.history_scroll = tk.Scrollbar(self.history_frame)
        self.history_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.history_listbox = tk.Listbox(self.history_frame, 
                                         yscrollcommand=self.history_scroll.set, 
                                         width=60, height=15, font=("Arial", 10))
        self.history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.history_scroll.config(command=self.history_listbox.yview)

        # Блок добавления новой задачи
        self.add_frame = tk.Frame(root)
        self.add_frame.pack(pady=10, fill=tk.X)

        self.task_label = tk.Label(self.add_frame, text="Новая задача:", font=("Arial", 10))
        self.task_label.grid(row=0, column=0, padx=5)
        
        self.task_entry = tk.Entry(self.add_frame, width=30, font=("Arial", 10))
        self.task_entry.grid(row=0, column=1, padx=5)
        
        self.type_label = tk.Label(self.add_frame, text="Тип:", font=("Arial", 10))
        self.type_label.grid(row=0, column=2, padx=5)
        
        self.type_entry = tk.Entry(self.add_frame, width=15, font=("Arial", 10))
        self.type_entry.grid(row=0, column=3, padx=5)
        
        self.add_btn = tk.Button(self.add_frame, text="➕ Добавить задачу", 
                                command=self.add_new_task, font=("Arial", 10))
        self.add_btn.grid(row=0, column=4, padx=5)

        # Блок фильтрации
        self.filter_frame = tk.Frame(root)
        self.filter_frame.pack(pady=5, fill=tk.X)

        self.filter_var = tk.StringVar(value="все")
        
        self.filter_label = tk.Label(self.filter_frame, text="Фильтр по типу:", font=("Arial", 10))
        self.filter_label.grid(row=1, column=0, padx=5)
        
        self.filter_menu = tk.OptionMenu(self.filter_frame, self.filter_var, 
                                        "все", "учёба", "спорт", "работа")
        self.filter_menu.config(font=("Arial", 10))
        self.filter_menu.grid(row=1, column=1, padx=5)
        
        self.apply_filter_btn = tk.Button(self.filter_frame, text="🔍 Фильтровать", 
                                         command=self.apply_filter, font=("Arial", 10))
        self.apply_filter_btn.grid(row=1, column=2, padx=5)

        # --- Загрузка данных при старте ---
        self.load_history()

    # --- Функции работы с данными ---
    def load_history(self):
        """Загружает историю из файла JSON при запуске."""
        if os.path.exists('tasks.json'):
            try:
                with open('tasks.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.history_data = data
                        self.update_history_display()
            except (json.JSONDecodeError, Exception):
                messagebox.showerror("Ошибка", "Не удалось прочитать файл истории. Он может быть повреждён.")
                return

    def save_history(self):
        """Сохраняет текущую историю в файл JSON."""
        try:
            with open('tasks.json', 'w', encoding='utf-8') as f:
                json.dump(self.history_data, f, ensure_ascii=False, indent=2)
            print("История сохранена в tasks.json")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить историю: {e}")

    # --- Функции логики приложения ---
    def generate_task(self):
        """Выбирает случайную задачу из списка и добавляет её в историю."""
        if not self.all_tasks:
            messagebox.showwarning("Нет задач", "Список задач пуст. Добавьте новые задачи.")
            return

        task = random.choice(self.all_tasks)
        
        # Формируем строку для отображения и хранения
        task_str = f"{task['name']} ({task['type']})"
        
        # Добавляем в историю (в память и в файл)
        self.history_data.append(task_str)
        self.save_history()
        
        # Обновляем виджет списка
        self.update_history_display()

    def add_new_task(self):
        """Добавляет новую задачу в общий список с проверкой ввода."""
        name = self.task_entry.get().strip()
        task_type = self.type_entry.get().strip()

        # Проверка корректности ввода (не пустая строка)
        if not name or not task_type:
            messagebox.showwarning("Ошибка ввода", "Поля 'Задача' и 'Тип' не могут быть пустыми.")
            return

        # Добавляем в общий пул задач
        new_task_dict = {"name": name.capitalize(), "type": task_type.lower()}
        
        # Проверка на дубликат (по имени и типу)
        if new_task_dict in self.all_tasks:
            messagebox.showinfo("Дубликат", "Такая задача уже есть в списке.")
            return

        self.all_tasks.append(new_task_dict)
        
        # Очищаем поля ввода
        self.task_entry.delete(0, tk.END)
        self.type_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", f"Задача '{name}' добавлена в пул!")

    def apply_filter(self):
        """Фильтрует отображаемую историю по выбранному типу."""
        filter_type = self.filter_var.get()
        
        if filter_type == "все":
            filtered_data = self.history_data
            print(f"Фильтр снят. Показаны все {len(filtered_data)} задач.")
            self.update_history_display(filtered_data)
            return

        filtered_data = [task for task in self.history_data if f"({filter_type})" in task]
        
        if not filtered_data:
            print(f"Нет задач типа '{filter_type}' в истории.")
            
        print(f"Отфильтровано {len(filtered_data)} задач типа '{filter_type}'.")
        
        self.update_history_display(filtered_data)

    # --- Вспомогательные функции UI ---
    def update_history_display(self, data=None):
        """Обновляет виджет Listbox данными из списка."""
        self.history_listbox.delete(0, tk.END) # Очищаем список
        
        # Используем переданные данные или основную историю
        display_data = data if data is not None else self.history_data
        
        for item in display_data:
            self.history_listbox.insert(tk.END, item)


# --- Запуск приложения ---
if __name__ == "__main__":
    root_window = tk.Tk()
    app = TaskGeneratorApp(root_window)
    root_window.mainloop()
