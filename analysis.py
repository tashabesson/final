import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from models import FinancialOperation, Category


class FinancialAnalyzer:
    def __init__(self, operations: List[FinancialOperation]):
        self.operations = operations
        self.df = self._create_dataframe()
    
    def _create_dataframe(self) -> pd.DataFrame:
        data = []
        for op in self.operations:
            data.append({
                'operation_id': op.operation_id,
                'amount': op.amount,
                'category_name': op.category.name,
                'category_type': op.category.category_type,
                'date': op.date,
                'comment': op.comment,
                'is_income': op.is_income,
                'is_expense': op.is_expense
            })
        return pd.DataFrame(data) if data else pd.DataFrame(columns=[
            'operation_id', 'amount', 'category_name', 'category_type', 
            'date', 'comment', 'is_income', 'is_expense'
        ])
    
    def get_balance(self) -> float:
        if self.df.empty:
            return 0.0
        total_income = self.df[self.df['is_income']]['amount'].sum()
        total_expenses = self.df[self.df['is_expense']]['amount'].sum()
        return total_income - total_expenses
    
    def get_total_by_category_type(self, category_type: str) -> float:
        if self.df.empty:
            return 0.0
        filtered_df = self.df[self.df['category_type'] == category_type.lower()]
        return filtered_df['amount'].sum()
    
    def get_total_by_category(self, category_name: str) -> float:
        if self.df.empty:
            return 0.0
        filtered_df = self.df[self.df['category_name'] == category_name]
        return filtered_df['amount'].sum()
    
    def get_categories_summary(self) -> Dict[str, float]:
        if self.df.empty:
            return {}
        return self.df.groupby('category_name')['amount'].sum().to_dict()
    
    def get_category_types_summary(self) -> Dict[str, float]:
        if self.df.empty:
            return {}
        return self.df.groupby('category_type')['amount'].sum().to_dict()
    
    def get_operations_by_period(self, start_date: datetime, end_date: datetime) -> List[FinancialOperation]:
        filtered_ops = [
            op for op in self.operations
            if start_date <= op.date <= end_date
        ]
        return filtered_ops

    def get_summary_by_period(self, start_date: datetime, end_date: datetime) -> Dict[str, float]:
        filtered_ops = self.get_operations_by_period(start_date, end_date)
        total_income = sum(op.amount for op in filtered_ops if op.is_income)
        total_expenses = sum(op.amount for op in filtered_ops if op.is_expense)
        return {
            'income': total_income,
            'expenses': total_expenses,
            'balance': total_income - total_expenses
        }
    
    def get_top_categories(self, n: int = 5, category_type: str = 'expense') -> Dict[str, float]:
        if self.df.empty:
            return {}
        filtered_df = self.df[self.df['category_type'] == category_type.lower()]
        top_categories = filtered_df.groupby('category_name')['amount'].sum().nlargest(n)
        return top_categories.to_dict()
    
    def get_monthly_summary(self) -> pd.DataFrame:
        if self.df.empty:
            return pd.DataFrame()
        df_copy = self.df.copy()
        df_copy['year_month'] = df_copy['date'].dt.to_period('M')
        monthly_summary = df_copy.groupby(['year_month', 'category_type'])['amount'].sum().unstack(fill_value=0)
        if 'expense' not in monthly_summary.columns:
            monthly_summary['expense'] = 0
        if 'income' not in monthly_summary.columns:
            monthly_summary['income'] = 0
        monthly_summary['balance'] = monthly_summary.get('income', 0) - monthly_summary.get('expense', 0)
        return monthly_summary.reset_index()
    
    def get_operations_for_visualization(self) -> pd.DataFrame:
        if self.df.empty:
            return pd.DataFrame()
        df_viz = self.df.copy()
        df_viz['date_str'] = df_viz['date'].dt.strftime('%Y-%m-%d')
        df_viz['year_month'] = df_viz['date'].dt.to_period('M')
        return df_viz