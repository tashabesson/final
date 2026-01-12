import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from models import FinancialOperation, Category
from storage import Storage
from analysis import FinancialAnalyzer
from utils import validate_amount, validate_date, clean_text, parse_amount, parse_date, sanitize_input

class FinancialPlannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Финансовый планировщик")
        self.root.geometry("1500x1200")
        self.storage = Storage()
        self.operations = self.storage.load_operations()
        self.create_widgets()
        self.refresh_operations_list()

    def create_widgets(self):
        input_frame = ttk.Frame(self.root, padding="10")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        operations_frame = ttk.Frame(self.root, padding="10")
        operations_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        analysis_frame = ttk.Frame(self.root, padding="10")
        analysis_frame.grid(row=0, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)
        operations_frame.columnconfigure(0, weight=1)
        operations_frame.rowconfigure(1, weight=1)
        analysis_frame.columnconfigure(0, weight=1)
        analysis_frame.rowconfigure(1, weight=1)

        ttk.Label(input_frame, text="Добавить новую операцию", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=4, pady=(0, 10))

        # Amount
        ttk.Label(input_frame, text="Сумма:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        self.amount_var = tk.StringVar()
        self.amount_entry = ttk.Entry(input_frame, textvariable=self.amount_var, width=15)
        self.amount_entry.grid(row=1, column=1, sticky=tk.W, padx=(0, 10))

        # Category
        ttk.Label(input_frame, text="Категория:").grid(row=1, column=2, sticky=tk.W, padx=(0, 5))
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, width=15)
        self.category_combo.grid(row=1, column=3, sticky=tk.W, padx=(0, 10))
        self.update_category_list()

        # Date
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=2, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.date_entry = ttk.Entry(input_frame, textvariable=self.date_var, width=15)
        self.date_entry.grid(row=2, column=1, sticky=tk.W, padx=(0, 10), pady=(5, 0))

        # Type
        ttk.Label(input_frame, text="Тип:").grid(row=2, column=2, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        self.type_var = tk.StringVar(value="expense")
        self.type_combo = ttk.Combobox(input_frame, textvariable=self.type_var, values=["income", "expense"], state="readonly", width=12)
        self.type_combo.grid(row=2, column=3, sticky=tk.W, padx=(0, 10), pady=(5, 0))

        self.type_combo['values'] = ["доход", "расход"]
        self.type_var.set("расход")

        # Comment
        ttk.Label(input_frame, text="Комментарий:").grid(row=3, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        self.comment_var = tk.StringVar()
        self.comment_entry = ttk.Entry(input_frame, textvariable=self.comment_var, width=40)
        self.comment_entry.grid(row=3, column=1, columnspan=3, sticky=(tk.W, tk.E), padx=(0, 10), pady=(5, 0))

        # Buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=4, column=0, columnspan=4, pady=(10, 0))

        self.add_button = ttk.Button(button_frame, text="Добавить операцию", command=self.add_operation)
        self.add_button.pack(side=tk.LEFT, padx=(0, 5))

        self.delete_button = ttk.Button(button_frame, text="Удалить выбранное", command=self.delete_selected_operation)
        self.delete_button.pack(side=tk.LEFT, padx=(0, 5))

        self.edit_button = ttk.Button(button_frame, text="Изменить", command=self.edit_selected_operation)
        self.edit_button.pack(side=tk.LEFT, padx=(0, 5))

        ttk.Label(operations_frame, text="Список операций", font=("Arial", 12, "bold")).grid(row=0, column=0, sticky=tk.W)

        columns = ('ID', 'Сумма', 'Категория', 'Тип', 'Дата', 'Комментарий')
        self.operations_tree = ttk.Treeview(operations_frame, columns=columns, show='headings', height=10)

        for col in columns:
            self.operations_tree.heading(col, text=col)
            self.operations_tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(operations_frame, orient=tk.VERTICAL, command=self.operations_tree.yview)
        self.operations_tree.configure(yscroll=scrollbar.set)

        self.operations_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))

        ttk.Label(analysis_frame, text="Анализ и визуализация", font=("Arial", 12, "bold")).grid(row=0, column=0, sticky=tk.W)

        analysis_buttons_frame = ttk.Frame(analysis_frame)
        analysis_buttons_frame.grid(row=1, column=0, pady=(10, 0))
        ttk.Button(analysis_buttons_frame, text="Показать баланс", command=self.show_balance).pack(fill=tk.X, pady=2)
        ttk.Button(analysis_buttons_frame, text="Доходы и расходы", command=self.show_income_vs_expenses).pack(fill=tk.X, pady=2)
        ttk.Button(analysis_buttons_frame, text="Расходы по категориям", command=self.show_expenses_by_category).pack(fill=tk.X, pady=2)
        ttk.Button(analysis_buttons_frame, text="Ежемесячная сводка", command=self.show_monthly_summary).pack(fill=tk.X, pady=2)
        ttk.Button(analysis_buttons_frame, text="Сводка за период", command=self.show_period_summary).pack(fill=tk.X, pady=2)

        self.plot_frame = ttk.Frame(analysis_frame)
        self.plot_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        analysis_frame.rowconfigure(2, weight=1)

        plot_controls_frame = ttk.Frame(analysis_frame)
        plot_controls_frame.grid(row=3, column=0, pady=5)

        self.save_plot_button = ttk.Button(plot_controls_frame, text="Сохранить график", command=self.save_current_plot)
        self.save_plot_button.pack(side=tk.LEFT, padx=(0, 5))

        self.current_canvas = None

        self.status_var = tk.StringVar(value="Готов")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E))
    
    def update_category_list(self):
        categories = set()
        for op in self.operations:
            categories.add(op.category.name)
        self.category_combo['values'] = sorted(list(categories))
    
    def add_operation(self):
        try:
            amount_str = self.amount_var.get().strip()
            if not validate_amount(amount_str):
                messagebox.showerror("Ошибка", "Пожалуйста, введите действительную сумму (например, 100.50)")
                return
            amount = parse_amount(amount_str)
            date_str = self.date_var.get().strip()
            if not validate_date(date_str):
                messagebox.showerror("Ошибка", "Пожалуйста, введите действительную дату (ГГГГ-ММ-ДД)")
                return
            date = parse_date(date_str)
            category_name = sanitize_input(self.category_var.get().strip())
            if not category_name:
                messagebox.showerror("Ошибка", "Пожалуйста, введите название категории")
                return
            category_type_rus = self.type_var.get().lower()
            category_type = "income" if category_type_rus == "доход" else "expense"
            if category_type not in ['income', 'expense']:
                messagebox.showerror("Ошибка", "Пожалуйста, выберите действительный тип (доход или расход)")
                return
            comment = sanitize_input(self.comment_var.get().strip())
            category = Category(category_name, category_type)
            operation = FinancialOperation(amount, category, date, comment)
            if not operation.operation_id:
                max_id = 0
                for op in self.operations:
                    if op.operation_id and op.operation_id > max_id:
                        max_id = op.operation_id
                operation.operation_id = max_id + 1
            self.operations.append(operation)
            success = self.storage.save_operations(self.operations)
            if not success:
                messagebox.showerror("Ошибка", "Не удалось сохранить операцию в файл")
                return
            self.update_category_list()
            self.refresh_operations_list()
            self.amount_var.set("")
            self.category_var.set("")
            self.comment_var.set("")
            self.status_var.set(f"Добавлена операция: {amount} {category_name} от {date_str}")
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла непредвиденная ошибка: {str(e)}")
    
    def delete_selected_operation(self):
        selection = self.operations_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите операцию для удаления")
            return
        item = self.operations_tree.item(selection[0])
        op_id = item['values'][0]
        for i, op in enumerate(self.operations):
            if op.operation_id == op_id:
                del self.operations[i]
                break
        success = self.storage.save_operations(self.operations)
        if not success:
            messagebox.showerror("Ошибка", "Не удалось сохранить изменения в файл")
            return
        self.refresh_operations_list()
        self.status_var.set(f"Удалена операция с ID: {op_id}")

    def edit_selected_operation(self):
        selection = self.operations_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите операцию для редактирования")
            return
        item = self.operations_tree.item(selection[0])
        op_values = item['values']
        op_id = op_values[0]
        operation_to_edit = None
        for op in self.operations:
            if op.operation_id == op_id:
                operation_to_edit = op
                break
        if not operation_to_edit:
            messagebox.showerror("Ошибка", "Операция не найдена")
            return
        self.amount_var.set(str(operation_to_edit.amount))
        self.category_var.set(operation_to_edit.category.name)
        self.date_var.set(operation_to_edit.date.strftime('%Y-%m-%d'))
        self.type_var.set("доход" if operation_to_edit.category.category_type == "income" else "расход")
        self.comment_var.set(operation_to_edit.comment)
        self.add_button.config(text="Обновить операцию", command=lambda: self.update_operation(operation_to_edit))

    def update_operation(self, operation_to_update):
        try:
            amount_str = self.amount_var.get().strip()
            if not validate_amount(amount_str):
                messagebox.showerror("Ошибка", "Пожалуйста, введите действительную сумму (например, 100.50)")
                return
            amount = parse_amount(amount_str)
            date_str = self.date_var.get().strip()
            if not validate_date(date_str):
                messagebox.showerror("Ошибка", "Пожалуйста, введите действительную дату (ГГГГ-ММ-ДД)")
                return
            date = parse_date(date_str)
            category_name = sanitize_input(self.category_var.get().strip())
            if not category_name:
                messagebox.showerror("Ошибка", "Пожалуйста, введите название категории")
                return
            category_type_rus = self.type_var.get().lower()
            category_type = "income" if category_type_rus == "доход" else "expense"
            if category_type not in ['income', 'expense']:
                messagebox.showerror("Ошибка", "Пожалуйста, выберите действительный тип (доход или расход)")
                return
            comment = sanitize_input(self.comment_var.get().strip())
            operation_to_update.amount = amount
            operation_to_update.category = Category(category_name, category_type)
            operation_to_update.date = date
            operation_to_update.comment = comment
            success = self.storage.save_operations(self.operations)
            if not success:
                messagebox.showerror("Ошибка", "Не удалось сохранить изменения в файл")
                return
            self.refresh_operations_list()
            self.amount_var.set("")
            self.category_var.set("")
            self.comment_var.set("")
            self.add_button.config(text="Добавить операцию", command=self.add_operation)
            self.status_var.set(f"Обновлена операция с ID: {operation_to_update.operation_id}")
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла непредвиденная ошибка: {str(e)}")
    
    def refresh_operations_list(self):
        for item in self.operations_tree.get_children():
            self.operations_tree.delete(item)
        for op in self.operations:
            category_type_rus = "доход" if op.category.category_type == "income" else "расход"
            self.operations_tree.insert('', tk.END, values=(
                op.operation_id or '',
                f"{op.amount:.2f}",
                op.category.name,
                category_type_rus,
                op.date.strftime('%Y-%m-%d'),
                op.comment
            ))
    
    def show_balance(self):
        analyzer = FinancialAnalyzer(self.operations)
        balance = analyzer.get_balance()
        income = analyzer.get_total_by_category_type('income')
        expenses = analyzer.get_total_by_category_type('expense')
        msg = f"Текущий баланс: {balance:.2f}\nВсего доходов: {income:.2f}\nВсего расходов: {expenses:.2f}"
        messagebox.showinfo("Информация о балансе", msg)
    
    def show_income_vs_expenses(self):
        for widget in self.plot_frame.winfo_children():
            widget.destroy()
        if not self.operations:
            label = ttk.Label(self.plot_frame, text="Нет данных для отображения")
            label.pack(expand=True)
            return
        analyzer = FinancialAnalyzer(self.operations)
        summary = analyzer.get_category_types_summary()
        fig, ax = plt.subplots(figsize=(6, 4))
        types = []
        for key in summary.keys():
            if key == 'income':
                types.append('Доход')
            elif key == 'expense':
                types.append('Расход')
            else:
                types.append(key)
        amounts = [summary[t] for t in summary.keys()]
        bars = ax.bar(types, amounts)
        ax.set_ylabel('Сумма')
        ax.set_title('Доходы и расходы')
        for bar, amount in zip(bars, amounts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{amount:.2f}',
                    ha='center', va='bottom')
        self.current_canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def show_expenses_by_category(self):
        for widget in self.plot_frame.winfo_children():
            widget.destroy()
        if not self.operations:
            label = ttk.Label(self.plot_frame, text="Нет данных для отображения")
            label.pack(expand=True)
            return
        analyzer = FinancialAnalyzer(self.operations)
        categories_summary = analyzer.get_categories_summary()
        expense_categories = {}
        for op in self.operations:
            if op.is_expense:
                cat_name = op.category.name
                if cat_name in expense_categories:
                    expense_categories[cat_name] += op.amount
                else:
                    expense_categories[cat_name] = op.amount
        if not expense_categories:
            label = ttk.Label(self.plot_frame, text="Нет данных о расходах для отображения")
            label.pack(expand=True)
            return
        fig, ax = plt.subplots(figsize=(6, 4))
        categories = list(expense_categories.keys())
        amounts = list(expense_categories.values())
        wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
        ax.set_title('Расходы по категориям')
        ax.axis('equal')
        self.current_canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def show_monthly_summary(self):
        for widget in self.plot_frame.winfo_children():
            widget.destroy()
        if not self.operations:
            label = ttk.Label(self.plot_frame, text="Нет данных для отображения")
            label.pack(expand=True)
            return
        analyzer = FinancialAnalyzer(self.operations)
        monthly_summary = analyzer.get_monthly_summary()
        if monthly_summary.empty:
            label = ttk.Label(self.plot_frame, text="Нет ежемесячных данных для отображения")
            label.pack(expand=True)
            return
        fig, ax = plt.subplots(figsize=(8, 5))
        months = monthly_summary['year_month'].astype(str)
        ax.plot(months, monthly_summary.get('income', [0]*len(months)), marker='o', label='Доход', linewidth=2)
        ax.plot(months, monthly_summary.get('expense', [0]*len(months)), marker='s', label='Расход', linewidth=2)
        ax.set_xlabel('Месяц')
        ax.set_ylabel('Сумма')
        ax.set_title('Ежемесячные доходы и расходы')
        ax.legend()
        ax.grid(True, linestyle='--', alpha=0.6)
        plt.xticks(rotation=45)
        plt.tight_layout()
        self.current_canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def show_period_summary(self):
        period_window = tk.Toplevel(self.root)
        period_window.title("Выберите период")
        period_window.geometry("400x200")
        date_frame = ttk.Frame(period_window, padding="10")
        date_frame.pack(fill=tk.BOTH, expand=True)
        ttk.Label(date_frame, text="Начальная дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky=tk.W, pady=5)
        start_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-01"))  # First day of current month
        start_date_entry = ttk.Entry(date_frame, textvariable=start_date_var, width=15)
        start_date_entry.grid(row=0, column=1, pady=5, padx=(10, 0))
        ttk.Label(date_frame, text="Конечная дата (ГГГГ-ММ-ДД):").grid(row=1, column=0, sticky=tk.W, pady=5)
        end_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))  # Today
        end_date_entry = ttk.Entry(date_frame, textvariable=end_date_var, width=15)
        end_date_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        result_frame = ttk.Frame(period_window, padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True)
        result_text = tk.Text(result_frame, height=8, width=50)
        result_scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=result_text.yview)
        result_text.configure(yscrollcommand=result_scrollbar.set)
        result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        result_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        def get_period_summary():
            try:
                start_date_str = start_date_var.get().strip()
                end_date_str = end_date_var.get().strip()
                if not validate_date(start_date_str) or not validate_date(end_date_str):
                    messagebox.showerror("Ошибка", "Пожалуйста, введите действительные даты (ГГГГ-ММ-ДД)")
                    return
                start_date = parse_date(start_date_str)
                end_date = parse_date(end_date_str)
                if start_date > end_date:
                    messagebox.showerror("Ошибка", "Начальная дата не может быть позже конечной даты")
                    return
                analyzer = FinancialAnalyzer(self.operations)
                summary = analyzer.get_summary_by_period(start_date, end_date)
                result_text.delete(1.0, tk.END)
                result_text.insert(tk.END, f"Период: {start_date_str} - {end_date_str}\n\n")
                result_text.insert(tk.END, f"Получено (доход): {summary['income']:.2f}\n")
                result_text.insert(tk.END, f"Потрачено (расход): {summary['expenses']:.2f}\n")
                result_text.insert(tk.END, f"Баланс: {summary['balance']:.2f}\n\n")
                if self.operations:
                    period_ops = [op for op in self.operations if start_date <= op.date <= end_date]
                    if period_ops:
                        result_text.insert(tk.END, "Доходы по категориям:\n")
                        income_by_category = {}
                        for op in period_ops:
                            if op.is_income:
                                if op.category.name not in income_by_category:
                                    income_by_category[op.category.name] = 0
                                income_by_category[op.category.name] += op.amount
                        for category, amount in income_by_category.items():
                            result_text.insert(tk.END, f"  {category}: {amount:.2f}\n")
                        result_text.insert(tk.END, "\nРасходы по категориям:\n")
                        expense_by_category = {}
                        for op in period_ops:
                            if op.is_expense:
                                if op.category.name not in expense_by_category:
                                    expense_by_category[op.category.name] = 0
                                expense_by_category[op.category.name] += op.amount
                        for category, amount in expense_by_category.items():
                            result_text.insert(tk.END, f"  {category}: {amount:.2f}\n")
                    else:
                        result_text.insert(tk.END, "За указанный период операций нет.")
                else:
                    result_text.insert(tk.END, "Нет операций для отображения.")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        button_frame = ttk.Frame(period_window, padding="10")
        button_frame.pack(fill=tk.X)
        ttk.Button(button_frame, text="Получить сводку", command=get_period_summary).pack()
        get_period_summary()

    def save_current_plot(self):
        if not self.current_canvas:
            messagebox.showwarning("Предупреждение", "Нет активного графика для сохранения")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("PDF files", "*.pdf"),
                ("All files", "*.*")
            ],
            title="Сохранить график как"
        )
        if not file_path:
            return
        try:
            fig = self.current_canvas.figure
            fig.savefig(file_path, bbox_inches='tight', dpi=300)
            self.status_var.set(f"График сохранен в {file_path}")
            messagebox.showinfo("Успешно", f"График успешно сохранен в {file_path}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить график: {str(e)}")