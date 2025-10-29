# Setup Instructions

## Step-by-Step Guide to Get Started

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Optional: Load sample data
python manage.py loaddata sample_data.json  # If you create this later
```

### 3. Create Admin User

```bash
python manage.py createsuperuser
```

Enter the following information:
- Username: `admin`
- Email: `admin@example.com`
- Password: (choose a strong password)

### 4. Run the Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` in your browser.

### 5. Create an Admin User Profile (Optional)

To make the superuser an admin:

1. Go to `http://127.0.0.1:8000/admin`
2. Login with your superuser credentials
3. Click on "Admin users" under ACCOUNTS
4. Click "Add Admin User"
5. Select the superuser you created
6. Save

### 6. Testing the Application

#### As a Donor:
1. Sign up at `http://127.0.0.1:8000/accounts/signup/`
2. Browse needs at `http://127.0.0.1:8000/needs/`
3. Make a donation
4. View your donations at `http://127.0.0.1:8000/my-donations/`

#### As an Orphanage (Admin creates):
1. Go to Admin panel
2. Add an orphanage (must be approved by admin)
3. Create an orphanage user
4. Login as the orphanage user
5. Post needs through the dashboard

#### As Admin:
1. Login with superuser credentials
2. Go to `/admin` or `/admin/dashboard/`
3. Approve orphanages
4. Manage users and donations

## Adding Google Maps

1. Get an API key from [Google Cloud Console](https://console.cloud.google.com/)
2. In `settings.py`, update:
   ```python
   GOOGLE_MAPS_API_KEY = 'your-actual-key'
   ```
3. Maps will display automatically for orphanages with latitude/longitude

## Enabling Email Notifications

Update in `settings.py`:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

For Gmail, you need to:
1. Enable 2-factor authentication
2. Generate an app-specific password
3. Use that password in settings

## Troubleshooting

### Migration Errors
If you get migration errors:
```bash
python manage.py migrate --fake
```

### Static Files Not Loading
```bash
python manage.py collectstatic
```

### Database Lock Error
Close all instances of the app and restart the server.

## Production Deployment

1. Set `DEBUG = False` in settings.py
2. Change `SECRET_KEY` to a secure random key
3. Use a production database (PostgreSQL)
4. Configure static file serving
5. Use a production WSGI server (gunicorn/uWSGI)
6. Set up a reverse proxy (nginx/Apache)

