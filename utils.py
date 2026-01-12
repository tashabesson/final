import re
from datetime import datetime
from typing import Union

def validate_amount(amount_str: str) -> bool:
    pattern = r'^\d+(\.\d{1,2})?$'
    return bool(re.match(pattern, amount_str.strip()))

def validate_date(date_str: str) -> bool:
    pattern = r'^\d{4}-\d{2}-\d{2}$'
    if not re.match(pattern, date_str.strip()):
        return False
    try:
        datetime.strptime(date_str.strip(), '%Y-%m-%d')
        return True
    except ValueError:
        return False

def validate_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))

def clean_text(text: str) -> str:
    cleaned = text.strip()
    cleaned = re.sub(r'\s+', ' ', cleaned)
    return cleaned

def format_currency(amount: Union[int, float], currency: str = "руб") -> str:
    return f"{amount:.2f} {currency}"

def parse_amount(amount_str: str) -> float:
    if not validate_amount(amount_str):
        raise ValueError(f"Неверный формат суммы: {amount_str}")
    return float(amount_str.strip())

def parse_date(date_str: str) -> datetime:
    if not validate_date(date_str):
        raise ValueError(f"Неверный формат даты: {date_str}. Дата должна быть в формате ГГГГ-ММ-ДД.")
    return datetime.strptime(date_str.strip(), '%Y-%m-%d')

def sanitize_input(input_str: str) -> str:
    sanitized = re.sub(r'<[^>]*>', '', input_str)
    sanitized = re.sub(r'[{}[\]\\;]', '', sanitized)
    return clean_text(sanitized)

def validate_category_name(name: str) -> bool:
    pattern = r'^[a-zA-Z0-9\s\-_]+$'
    return bool(re.match(pattern, name.strip())) and len(name.strip()) > 0

def validate_comment(comment: str) -> bool:
    pattern = r'^[a-zA-Z0-9\s\-\.,!?;:\'"()]+$'
    return bool(re.match(pattern, comment))