# Crown & Comb

A luxury hair salon and barbershop booking web application built with React 18, Vite, and a Django JSON API backend.

## Setup & Running

### Backend
1. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run migrations and seed demo data:
   ```bash
   python manage.py makemigrations booking
   python manage.py migrate
   python manage.py seed_demo
   ```
4. Start the Django server:
   ```bash
   python manage.py runserver
   ```

### Frontend
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```

## Management
- Business details, hours, services, stylists, and appointments can be managed via the Django Admin at `http://localhost:8000/admin/`.
- Demo superuser login: `admin` / `admin12345` (local use only).
- Booking confirmations and notifications are printed directly to the server console.
