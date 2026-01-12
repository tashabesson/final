import re
from datetime import datetime
from typing import Optional

class Category:
    def __init__(self, name: str, category_type: str):
        self.name = self._validate_name(name)
        self.category_type = self._validate_category_type(category_type)
    
    def _validate_name(self, name: str) -> str:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Категория не может быть пустой")
        return name.strip()
    
    def _validate_category_type(self, category_type: str) -> str:
        category_type = category_type.lower().strip()
        if category_type not in ['income', 'expense']:
            raise ValueError("Тип операции должен быть расходом или доходом")
        return category_type
    
    def __str__(self):
        return f"{self.name} ({self.category_type})"
    
    def __repr__(self):
        return f"Category(name='{self.name}', type='{self.category_type}')"

class FinancialOperation:
    def __init__(self, amount: float, category: Category, date: datetime, 
                 comment: str = "", operation_id: Optional[int] = None):
        self.amount = self._validate_amount(amount)
        self.category = self._validate_category(category)
        self.date = self._validate_date(date)
        self.comment = self._validate_comment(comment)
        self.operation_id = operation_id
    
    def _validate_amount(self, amount: float) -> float:
        if not isinstance(amount, (int, float)):
            raise ValueError("Сумма должна быть числом")
        if amount < 0:
            raise ValueError("Сумма не может быть меньше 0")
        return float(amount)
    
    def _validate_category(self, category: Category) -> Category:
        if not isinstance(category, Category):
            raise ValueError("Категория должна быть объектом класса Category")
        return category
    
    def _validate_date(self, date: datetime) -> datetime:
        if not isinstance(date, datetime):
            raise ValueError("Дата должна быть объектом datetime")
        return date
    
    def _validate_comment(self, comment: str) -> str:
        if not isinstance(comment, str):
            raise ValueError("Комментарий должен быть строкой")
        return comment.strip()
    
    @property
    def is_income(self) -> bool:
        return self.category.category_type == 'income'
    
    @property
    def is_expense(self) -> bool:
        return self.category.category_type == 'expense'
    
    def __str__(self):
        return f"{self.amount} {self.category} on {self.date.strftime('%Y-%m-%d')} - {self.comment}"
    
    def __repr__(self):
        return f"FinancialOperation(id={self.operation_id}, amount={self.amount}, category='{self.category.name}', date='{self.date}')"