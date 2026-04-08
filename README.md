# Ecommerce Project

A Django-based ecommerce application with product browsing, cart management, customer authentication, address management, checkout, order history, and SSLCOMMERZ payment integration.

## Features

- Product catalog with category filtering and product detail pages
- Session-based and authenticated-user cart support
- Customer registration, login, logout, email verification, and password reset
- Google login support through `django-allauth`
- Address book management for checkout
- Checkout flow with cash on delivery and SSLCOMMERZ
- Order placement, order success page, order history, and cancellation flow
- Django admin for managing products, customers, carts, and orders

## Tech Stack

- Python 3.12
- Django 6.0
- SQLite by default, with environment-based database settings
- `django-allauth` for authentication/social login
- `sslcommerz-lib` for online payments
- Pillow for image handling

## Project Structure

```text
ecommerce_project/
├── core/                 # Home page app
├── customers/            # Auth, profile, addresses, checkout, payments
├── orders/               # Order and order item models
├── products/             # Categories, products, cart, catalog views
├── static/               # CSS and JS assets
├── templates/            # Shared templates
├── media/                # Uploaded product/category images (local)
├── ecommerce_project/    # Django settings, root URLs, WSGI/ASGI
├── .env.example          # Example environment configuration
├── manage.py
└── requirements.txt
```

## Requirements

- Python 3.12+
- `pip`
- A virtual environment tool such as `venv`
- SMTP credentials if you want email verification and password reset emails to work
- SSLCOMMERZ sandbox/live credentials if you want online payments enabled

## Local Setup

1. Clone the repository and move into the project folder.
2. Create a virtual environment.
3. Install dependencies.
4. Create a local `.env` file from `.env.example`.
5. Run migrations.
6. Create a superuser.
7. Start the development server.

Example commands:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open the app at `http://127.0.0.1:8000/`.

## Environment Variables

The project reads configuration from a local `.env` file. Copy `.env.example` and update the values as needed.

### Core Django

```env
DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
SITE_ID=1
APP_BASE_URL=http://127.0.0.1:8000
```

### Database

SQLite works out of the box. You can also point these values to another Django-supported database backend.

```env
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=/absolute/path/to/your/project/db.sqlite3
DB_USER=
DB_PASSWORD=
DB_HOST=
DB_PORT=
```

For local development, a simple SQLite value can be:

```env
DB_NAME=/absolute/path/to/ecommerce_project/db.sqlite3
```

### Email

These settings are used for verification emails and password reset links.

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your-email@example.com
EMAIL_HOST_PASSWORD=your-email-app-password
DEFAULT_FROM_EMAIL=your-email@example.com
```

For development, you can use Django's console backend instead:

```env
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

### SSLCOMMERZ

Required only if you want to use card/mobile-banking checkout through SSLCOMMERZ.

```env
SSLCOMMERZ_STORE_ID=your-sslcommerz-store-id
SSLCOMMERZ_STORE_PASSWORD=your-sslcommerz-store-password
SSLCOMMERZ_IS_SANDBOX=True
SSLCOMMERZ_SUCCESS_URL=http://127.0.0.1:8000/customers/payment/success/
SSLCOMMERZ_FAIL_URL=http://127.0.0.1:8000/customers/payment/fail/
SSLCOMMERZ_CANCEL_URL=http://127.0.0.1:8000/customers/payment/cancel/
```

If you do not plan to use SSLCOMMERZ right away, you can still run the project and use cash on delivery.

## Authentication Notes

- Regular signup creates a customer account and sends an email verification link.
- Password reset is email-based.
- Google login is enabled through `django-allauth`.

To finish Google login setup, you will need to:

1. Create a Google OAuth app in the Google Cloud Console.
2. Add the callback URL:
   `http://localhost:8000/accounts/google/login/callback/`
3. Create a Django admin `SocialApp` entry for Google and connect it to the current `Site`.

## Common Commands

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
