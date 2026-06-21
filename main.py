import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

data_file = "movies.json"


class MovieLibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library")

        # Хранилище фильмов
        self.movies = []
        self.load_data()

        # \\\ Форма ввода ///
        input_frame = ttk.LabelFrame(root, text="Добавить фильм", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Название
        ttk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w", pady=2)
        self.title_entry = ttk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, pady=2, padx=5)

        # Жанр
        ttk.Label(input_frame, text="Жанр:").grid(row=1, column=0, sticky="w", pady=2)
        self.genre_entry = ttk.Entry(input_frame, width=30)
        self.genre_entry.grid(row=1, column=1, pady=2, padx=5)

        # Год выпуска
        ttk.Label(input_frame, text="Год выпуска:").grid(row=2, column=0, sticky="w", pady=2)
        self.year_entry = ttk.Entry(input_frame, width=30)
        self.year_entry.grid(row=2, column=1, pady=2, padx=5)

        # Рейтинг
        ttk.Label(input_frame, text="Рейтинг (0–10):").grid(row=3, column=0, sticky="w", pady=2)
        self.rating_entry = ttk.Entry(input_frame, width=30)
        self.rating_entry.grid(row=3, column=1, pady=2, padx=5)

        # Кнопка добавления
        add_btn = ttk.Button(input_frame, text="Добавить фильм", command=self.add_movie)
        add_btn.grid(row=4, column=0, columnspan=2, pady=10)

        # \\\ Фильтрация ///
        filter_frame = ttk.LabelFrame(root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Жанр (частичное совпадение):").grid(row=0, column=0, sticky="w")
        self.filter_genre_entry = ttk.Entry(filter_frame, width=20)
        self.filter_genre_entry.grid(row=0, column=1, padx=5)

        ttk.Label(filter_frame, text="Год:").grid(row=0, column=2, sticky="w")
        self.filter_year_entry = ttk.Entry(filter_frame, width=10)
        self.filter_year_entry.grid(row=0, column=3, padx=5)

        apply_filter_btn = ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter)
        apply_filter_btn.grid(row=0, column=4, padx=10)

        clear_filter_btn = ttk.Button(filter_frame, text="Сбросить фильтр", command=self.clear_filter)
        clear_filter_btn.grid(row=0, column=5, padx=5)

        # <<< Таблица >>>
        columns = ("title", "genre", "year", "rating")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
        self.tree.heading("title", text="Название")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("year", text="Год")
        self.tree.heading("rating", text="Рейтинг")

        self.tree.column("title", width=200)
        self.tree.column("genre", width=150)
        self.tree.column("year", width=80, anchor="center")
        self.tree.column("rating", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        scrollbar.pack(side="right", fill="y", pady=5)

        # Инициализация таблицы
        self.refresh_table()

    # <<< Валидация и добавление >>>
    def add_movie(self):
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year_str = self.year_entry.get().strip()
        rating_str = self.rating_entry.get().strip()

        if not title or not genre:
            messagebox.showerror("Ошибка!", "Название и жанр обязательны!")
            return

        # Проверка года
        if not year_str.isdigit():
            messagebox.showerror("Ошибка!", "Год должен быть числом!")
            return
        year = int(year_str)

        # Проверка рейтинга
        try:
            rating = float(rating_str.replace(",", "."))
            if not (0 <= rating <= 10):
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом от 0 до 10.")
            return

        movie = {
            "title": title,
            "genre": genre,
            "year": year,
            "rating": rating
        }
        self.movies.append(movie)
        self.save_data()
        self.refresh_table()
        self.clear_inputs()

    def clear_inputs(self):
        self.title_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)

    # <<< Отображение в таблице >>>
    def refresh_table(self, data=None):
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        display_data = data if data is not None else self.movies
        for m in display_data:
            self.tree.insert("", "end", values=(m["title"], m["genre"], m["year"], m["rating"]))

    # >>> Фильтрация <<<
    def apply_filter(self):
        genre_filter = self.filter_genre_entry.get().lower().strip()
        year_filter = self.filter_year_entry.get().strip()

        filtered = self.movies[:]

        if genre_filter:
            filtered = [m for m in filtered if genre_filter in m["genre"].lower()]

        if year_filter:
            if not year_filter.isdigit():
                messagebox.showerror("Ошибка", "Для фильтра по году введите число.")
                return
            year_val = int(year_filter)
            filtered = [m for m in filtered if m["year"] == year_val]

        self.refresh_table(filtered)

    def clear_filter(self):
        self.filter_genre_entry.delete(0, tk.END)
        self.filter_year_entry.delete(0, tk.END)
        self.refresh_table()

    # ||| JSON: сохранение/загрузка |||
    def save_data(self):
        try:
            with open(data_file, "w", encoding="utf-8") as f:
                json.dump(self.movies, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    def load_data(self):
        if not os.path.exists(data_file):
            return
        try:
            with open(data_file, "r", encoding="utf-8") as f:
                self.movies = json.load(f)
        except (json.JSONDecodeError, Exception):
            # Если файл битый — начинаем с пустого списка
            self.movies = []


if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibraryApp(root)
    root.mainloop()
