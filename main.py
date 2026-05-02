import tkinter as tk
from tkinter import ttk, messagebox
import json
import os


class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker - Трекер прочитанных книг")
        self.root.geometry("900x600")

        self.data_file = "books.json"
        self.books = []

        self.setup_ui()
        self.load_data()
        self.load_table()

    def setup_ui(self):
        # Frame для ввода данных
        input_frame = tk.LabelFrame(self.root, text="Добавление книги", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Поля ввода
        tk.Label(input_frame, text="Название книги:").grid(row=0, column=0, sticky="w")
        self.title_entry = tk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(input_frame, text="Автор:").grid(row=0, column=2, sticky="w")
        self.author_entry = tk.Entry(input_frame, width=30)
        self.author_entry.grid(row=0, column=3, padx=5, pady=2)

        tk.Label(input_frame, text="Жанр:").grid(row=1, column=0, sticky="w")
        self.genre_entry = tk.Entry(input_frame, width=30)
        self.genre_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(input_frame, text="Количество страниц:").grid(row=1, column=2, sticky="w")
        self.pages_entry = tk.Entry(input_frame, width=30)
        self.pages_entry.grid(row=1, column=3, padx=5, pady=2)

        # Кнопка добавления
        self.add_button = tk.Button(input_frame, text="Добавить книгу",
                                    command=self.add_book, bg="#4CAF50", fg="white")
        self.add_button.grid(row=2, column=0, columnspan=4, pady=10)

        # Frame для фильтрации
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(filter_frame, text="По жанру:").grid(row=0, column=0, sticky="w")
        self.genre_filter = tk.Entry(filter_frame, width=20)
        self.genre_filter.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(filter_frame, text="Мин. страниц:").grid(row=0, column=2, sticky="w")
        self.pages_filter = tk.Entry(filter_frame, width=10)
        self.pages_filter.grid(row=0, column=3, padx=5, pady=2)

        self.filter_button = tk.Button(filter_frame, text="Применить фильтр",
                                       command=self.apply_filter, bg="#2196F3", fg="white")
        self.filter_button.grid(row=0, column=4, padx=10)

        self.reset_button = tk.Button(filter_frame, text="Сбросить фильтр",
                                      command=self.reset_filter, bg="#FF9800", fg="white")
        self.reset_button.grid(row=0, column=5, padx=10)

        # Таблица для отображения данных
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Создание Treeview
        columns = ("Название", "Автор", "Жанр", "Страницы")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        # Определение заголовков
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=200)

        # Скроллбары
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Размещение элементов
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Кнопки управления
        control_frame = tk.Frame(self.root)
        control_frame.pack(fill="x", padx=10, pady=5)

        self.save_button = tk.Button(control_frame, text="Сохранить в JSON",
                                     command=self.save_data, bg="#9C27B0", fg="white")
        self.save_button.pack(side="left", padx=5)

        self.delete_button = tk.Button(control_frame, text="Удалить выбранное",
                                       command=self.delete_book, bg="#f44336", fg="white")
        self.delete_button.pack(side="left", padx=5)

        # Статус бар
        self.status_label = tk.Label(self.root, text="Готов к работе", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side="bottom", fill="x")

    def validate_input(self):
        """Проверка корректности ввода"""
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        genre = self.genre_entry.get().strip()
        pages = self.pages_entry.get().strip()

        # Проверка на пустые поля
        if not title or not author or not genre or not pages:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return None

        # Проверка количества страниц
        try:
            pages = int(pages)
            if pages <= 0:
                messagebox.showerror("Ошибка", "Количество страниц должно быть положительным числом!")
                return None
        except ValueError:
            messagebox.showerror("Ошибка", "Количество страниц должно быть целым числом!")
            return None

        return {
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages
        }

    def add_book(self):
        """Добавление книги в список"""
        book_data = self.validate_input()
        if book_data:
            self.books.append(book_data)
            self.load_table()
            self.clear_entries()
            self.status_label.config(text=f"Книга '{book_data['title']}' добавлена")

    def delete_book(self):
        """Удаление выбранной книги"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите книгу для удаления!")
            return

        item = self.tree.item(selected_item[0])
        values = item['values']

        # Найти и удалить книгу из списка
        for i, book in enumerate(self.books):
            if (book['title'] == values[0] and
                    book['author'] == values[1] and
                    book['genre'] == values[2] and
                    book['pages'] == int(values[3])):
                del self.books[i]
                break

        self.load_table()
        self.status_label.config(text="Книга удалена")

    def apply_filter(self):
        """Применение фильтров"""
        genre_filter = self.genre_filter.get().strip().lower()
        pages_filter = self.pages_filter.get().strip()

        # Проверка фильтра по страницам
        min_pages = 0
        if pages_filter:
            try:
                min_pages = int(pages_filter)
            except ValueError:
                messagebox.showerror("Ошибка", "Минимальное количество страниц должно быть числом!")
                return

        filtered_books = self.books

        # Фильтрация по жанру
        if genre_filter:
            filtered_books = [book for book in filtered_books
                              if genre_filter in book['genre'].lower()]

        # Фильтрация по количеству страниц
        if min_pages > 0:
            filtered_books = [book for book in filtered_books
                              if book['pages'] >= min_pages]

        self.load_table(filtered_books)
        self.status_label.config(text=f"Найдено книг: {len(filtered_books)}")

    def reset_filter(self):
        """Сброс фильтров"""
        self.genre_filter.delete(0, tk.END)
        self.pages_filter.delete(0, tk.END)
        self.load_table()
        self.status_label.config(text="Фильтр сброшен")

    def load_table(self, books=None):
        """Загрузка данных в таблицу"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        if books is None:
            books = self.books

        # Добавление данных
        for book in books:
            self.tree.insert("", "end", values=(
                book['title'],
                book['author'],
                book['genre'],
                book['pages']
            ))

    def clear_entries(self):
        """Очистка полей ввода"""
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.pages_entry.delete(0, tk.END)

    def save_data(self):
        """Сохранение данных в JSON файл"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.books, f, ensure_ascii=False, indent=4)
            self.status_label.config(text="Данные сохранены в books.json")
            messagebox.showinfo("Успех", "Данные успешно сохранены!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {str(e)}")

    def load_data(self):
        """Загрузка данных из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.books = json.load(f)
                self.status_label.config(text=f"Загружено книг: {len(self.books)}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {str(e)}")


def main():
    root = tk.Tk()
    app = BookTracker(root)
    root.mainloop()


if __name__ == "__main__":
    main()