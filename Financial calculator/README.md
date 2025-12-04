# Finance Tool (Django)

This is a minimal Django application that provides:

- User registration and login
- Account model with balance and transactions
- Deposit and withdraw functionality
- A simple EMI calculator (uses `pandas` for amortization schedule)

Getting started

1. Create a virtual environment and activate it.

   Windows PowerShell:

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r "requirements.txt"
```

2. Run migrations and start server:

```
python manage.py migrate
python manage.py runserver
```

3. Open `http://127.0.0.1:8000/` in your browser.

Notes

- Replace `SECRET_KEY` in `banking/settings.py` for production.
- This is a starting point; other calculators can be added under `core.views` and templates.
