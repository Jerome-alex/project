# Teachers Timetable Generator (Django + Genetic Algorithm)

## Setup
1. Create virtualenv: `python -m venv venv` and `source venv/bin/activate` (Windows: `venv\Scripts\activate`).
2. Install: `pip install -r requirements.txt`.
3. Make migrations and create superuser:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py createsuperuser
   ```
4. Run server: `python manage.py runserver` and open `http://127.0.0.1:8000/login/`.
