import unittest
from datetime import datetime
from models import FinancialOperation, Category
from analysis import FinancialAnalyzer
from utils import validate_amount, validate_date, clean_text, parse_amount, parse_date, sanitize_input
import pandas as pd

class TestCategory(unittest.TestCase):
    def test_valid_category_creation(self):
        category = Category("Food", "expense")
        self.assertEqual(category.name, "Food")
        self.assertEqual(category.category_type, "expense")
        category = Category("Salary", "income")
        self.assertEqual(category.name, "Salary")
        self.assertEqual(category.category_type, "income")
    
    def test_invalid_category_type(self):
        with self.assertRaises(ValueError):
            Category("Test", "invalid_type")
    
    def test_empty_category_name(self):
        with self.assertRaises(ValueError):
            Category("", "expense")
        with self.assertRaises(ValueError):
            Category("   ", "expense")

class TestFinancialOperation(unittest.TestCase):
    def setUp(self):
        self.income_category = Category("Salary", "income")
        self.expense_category = Category("Food", "expense")
        self.test_date = datetime(2023, 10, 15)
    
    def test_valid_operation_creation(self):
        operation = FinancialOperation(
            amount=100.50,
            category=self.income_category,
            date=self.test_date,
            comment="Monthly salary"
        )
        self.assertEqual(operation.amount, 100.50)
        self.assertEqual(operation.category, self.income_category)
        self.assertEqual(operation.date, self.test_date)
        self.assertEqual(operation.comment, "Monthly salary")
        self.assertTrue(operation.is_income)
        self.assertFalse(operation.is_expense)
    
    def test_expense_operation(self):
        operation = FinancialOperation(
            amount=50.25,
            category=self.expense_category,
            date=self.test_date,
            comment="Groceries"
        )
        self.assertEqual(operation.amount, 50.25)
        self.assertEqual(operation.category, self.expense_category)
        self.assertTrue(operation.is_expense)
        self.assertFalse(operation.is_income)
    
    def test_negative_amount_raises_error(self):
        with self.assertRaises(ValueError):
            FinancialOperation(
                amount=-100,
                category=self.income_category,
                date=self.test_date
            )
    
    def test_non_numeric_amount_raises_error(self):
        with self.assertRaises(ValueError):
            FinancialOperation(
                amount="not_a_number",
                category=self.income_category,
                date=self.test_date
            )
    
    def test_invalid_category_raises_error(self):
        with self.assertRaises(ValueError):
            FinancialOperation(
                amount=100,
                category="not_a_category",
                date=self.test_date
            )

class TestFinancialAnalyzer(unittest.TestCase):
    def setUp(self):
        self.income_category = Category("Salary", "income")
        self.expense_category = Category("Food", "expense")
        self.transport_category = Category("Transport", "expense")
        self.operations = [
            FinancialOperation(2000, self.income_category, datetime(2023, 10, 1), "Monthly salary"),
            FinancialOperation(500, self.expense_category, datetime(2023, 10, 5), "Groceries"),
            FinancialOperation(100, self.transport_category, datetime(2023, 10, 10), "Bus ticket"),
            FinancialOperation(1500, self.income_category, datetime(2023, 11, 1), "Bonus"),
            FinancialOperation(300, self.expense_category, datetime(2023, 11, 5), "Dining out")
        ]
        self.analyzer = FinancialAnalyzer(self.operations)
    
    def test_get_balance(self):
        balance = self.analyzer.get_balance()
        expected_balance = (2000 + 1500) - (500 + 100 + 300)
        self.assertEqual(balance, expected_balance)
    
    def test_get_total_by_category_type(self):
        income_total = self.analyzer.get_total_by_category_type('income')
        self.assertEqual(income_total, 2000 + 1500)
        
        expense_total = self.analyzer.get_total_by_category_type('expense')
        self.assertEqual(expense_total, 500 + 100 + 300)
    
    def test_get_total_by_category(self):
        food_total = self.analyzer.get_total_by_category('Food')
        self.assertEqual(food_total, 500 + 300)
        
        transport_total = self.analyzer.get_total_by_category('Transport')
        self.assertEqual(transport_total, 100)
    
    def test_get_categories_summary(self):
        summary = self.analyzer.get_categories_summary()
        self.assertIn('Food', summary)
        self.assertIn('Transport', summary)
        self.assertIn('Salary', summary)
        self.assertEqual(summary['Food'], 500 + 300)
        self.assertEqual(summary['Transport'], 100)
        self.assertEqual(summary['Salary'], 2000 + 1500)
    
    def test_get_operations_by_period(self):
        start_date = datetime(2023, 10, 1)
        end_date = datetime(2023, 10, 31)
        ops_in_period = self.analyzer.get_operations_by_period(start_date, end_date)
        self.assertEqual(len(ops_in_period), 3)
        for op in ops_in_period:
            self.assertGreaterEqual(op.date, start_date)
            self.assertLessEqual(op.date, end_date)
    
    def test_get_top_categories(self):
        top_expenses = self.analyzer.get_top_categories(n=2, category_type='expense')
        self.assertEqual(len(top_expenses), 2)
        self.assertIn('Food', top_expenses)
        self.assertEqual(top_expenses['Food'], 500 + 300)

class TestUtils(unittest.TestCase):
    
    def test_validate_amount(self):
        self.assertTrue(validate_amount("100"))
        self.assertTrue(validate_amount("100.5"))
        self.assertTrue(validate_amount("100.50"))
        self.assertTrue(validate_amount("0"))
        self.assertFalse(validate_amount(""))
        self.assertFalse(validate_amount("abc"))
        self.assertFalse(validate_amount("-100"))
        self.assertFalse(validate_amount("100.50.25"))
    
    def test_validate_date(self):
        self.assertTrue(validate_date("2023-10-15"))
        self.assertTrue(validate_date("2020-02-29"))
        self.assertFalse(validate_date(""))
        self.assertFalse(validate_date("2023-13-01"))
        self.assertFalse(validate_date("2023-12-32"))
        self.assertFalse(validate_date("2023/10/15"))
        self.assertFalse(validate_date("15-10-2023"))
    
    def test_clean_text(self):
        self.assertEqual(clean_text("  hello  world  "), "hello world")
        self.assertEqual(clean_text("\thello\nworld\t"), "hello world")
        self.assertEqual(clean_text("hello    world"), "hello world")
        self.assertEqual(clean_text("hello world"), "hello world")
    
    def test_parse_amount(self):
        self.assertEqual(parse_amount("100"), 100.0)
        self.assertEqual(parse_amount("100.5"), 100.5)
        self.assertEqual(parse_amount("0"), 0.0)
        with self.assertRaises(ValueError):
            parse_amount("invalid")
        with self.assertRaises(ValueError):
            parse_amount("")
    
    def test_parse_date(self):
        date = parse_date("2023-10-15")
        self.assertEqual(date.year, 2023)
        self.assertEqual(date.month, 10)
        self.assertEqual(date.day, 15)
        with self.assertRaises(ValueError):
            parse_date("invalid")
        with self.assertRaises(ValueError):
            parse_date("2023-13-01")
    
    def test_sanitize_input(self):
        self.assertEqual(sanitize_input("<script>alert('xss')</script>"), "alert('xss')")
        self.assertEqual(sanitize_input("normal text"), "normal text")
        self.assertEqual(sanitize_input("text with < > symbols"), "text with symbols")

if __name__ == '__main__':
    unittest.main()