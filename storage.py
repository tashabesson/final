import csv
import os
from datetime import datetime
from typing import List
from models import FinancialOperation, Category

class Storage:
    def __init__(self, filename: str = "data/operations.csv"):
        self.filename = filename
        self.ensure_data_directory_exists()
        self.create_csv_if_not_exists()
    
    def ensure_data_directory_exists(self):
        directory = os.path.dirname(self.filename)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def create_csv_if_not_exists(self):
        if not os.path.exists(self.filename):
            with open(self.filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['operation_id', 'amount', 'category_name', 'category_type', 'date', 'comment'])
    
    def save_operations(self, operations: List[FinancialOperation]) -> bool:
        try:
            with open(self.filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['operation_id', 'amount', 'category_name', 'category_type', 'date', 'comment'])
                for op in operations:
                    writer.writerow([
                        op.operation_id,
                        op.amount,
                        op.category.name,
                        op.category.category_type,
                        op.date.isoformat(),
                        op.comment
                    ])
            return True
        except Exception as e:
            print(f"Ошибка сохранения операции: {e}")
            return False
    
    def load_operations(self) -> List[FinancialOperation]:
        operations = []
        try:
            if not os.path.exists(self.filename):
                return operations
                
            with open(self.filename, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                for row in reader:
                    category = Category(row['category_name'], row['category_type'])
                    date = datetime.fromisoformat(row['date'])
                    operation = FinancialOperation(
                        amount=float(row['amount']),
                        category=category,
                        date=date,
                        comment=row['comment'],
                        operation_id=int(row['operation_id']) if row['operation_id'] else None
                    )
                    operations.append(operation)
        except Exception as e:
            print(f"Ошибка загрузки операции: {e}")
        return operations
    
    def add_operation(self, operation: FinancialOperation) -> bool:
        try:
            operations = self.load_operations()
            operations.append(operation)
            return self.save_operations(operations)
        except Exception as e:
            print(f"Ошибка добавления операции: {e}")
            return False