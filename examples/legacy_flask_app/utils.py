"""Legacy utility functions — no docstrings, no type hints."""

import hashlib
import re
import json
from datetime import datetime


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def format_date(dt, fmt='%Y-%m-%d %H:%M:%S'):
    if isinstance(dt, str):
        dt = datetime.fromisoformat(dt)
    return dt.strftime(fmt)


def paginate(items, page=1, per_page=20):
    start = (page - 1) * per_page
    end = start + per_page
    return {
        'items': items[start:end],
        'total': len(items),
        'page': page,
        'per_page': per_page,
        'pages': (len(items) + per_page - 1) // per_page,
    }


def sanitize_input(text):
    if not isinstance(text, str):
        return text
    text = text.strip()
    text = re.sub(r'<[^>]+>', '', text)
    text = text.replace('&', '&amp;').replace('"', '&quot;')
    return text


def export_to_json(data, filepath):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)
