# 🏠 Children's Home Donation Platform

A secure and community-driven web application that connects donors with registered orphanages. The system is built to ensure transparency, trust, and simplicity in supporting children's homes.

## ✨ Key Features

- 🔐 **User Authentication** — Secure signup and login for donors
- 🏠 **Admin-Controlled Orphanage Registration** — Only the site owner can register and approve orphanages
- 🧺 **Needs Posting System** — Approved orphanages can log in and post urgent needs
- 💸 **Donation Fulfillment** — Donors can view and fulfill posted needs; solved posts disappear automatically
- 🔔 **Notifications** — Email or SMS alerts for donation confirmations and updates
- 🗺️ **Google Maps Integration** — Locate nearby orphanages easily
- 📊 **Admin Dashboard** — Manage users, orphanages, donations, and system analytics
- 💬 **Transparency Reports** — Display donation impacts and usage summaries
- 📱 **Responsive Design** — Fully functional across mobile, tablet, and desktop

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Childrens-Home-Donation
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create an admin account.

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open your browser and navigate to `http://127.0.0.1:8000`
   - Admin panel: `http://127.0.0.1:8000/admin`

## 📁 Project Structure

```
Childrens-Home-Donation/
├── accounts/           # User authentication & profiles
├── donations/          # Donation system & transparency reports
├── orphanages/         # Orphanage management & needs posting
├── donation_project/   # Main project settings
├── templates/          # HTML templates
├── static/             # CSS, JS, images
├── media/              # User uploads (images, files)
└── requirements.txt    # Python dependencies
```

## 🎯 How It Works

### For Donors
1. **Sign up** and create an account
2. **Browse urgent needs** posted by orphanages
3. **Make donations** (items, money, or volunteer services)
4. **Track your donations** and see their impact
5. **View transparency reports** to see how donations are used

### For Orphanages
1. **Get registered** by the admin
2. **Login** to your orphanage dashboard
3. **Post urgent needs** (food, clothing, school supplies, etc.)
4. **Track donations** received
5. **Create transparency reports** showing impact

### For Admins
1. **Review and approve** orphanage registrations
2. **Manage users** and orphanages
3. **Monitor donations** and system analytics
4. **View reports** and ensure transparency

   🤖 Chatbot Assistance

Our platform includes an interactive chatbot to guide donors, orphanages, and admins through common tasks and questions.

💬 Key Capabilities

Instant guidance for donors
“How do I donate?” → Step-by-step donation instructions
“Where do donations go?” → Information on orphanage support
“How do I register?” → Account creation guidance
   Orphanage support
“How to post needs?” → Instructions for adding urgent requirements
“How to track donations?” → Viewing donations for your orphanage

Admin assistance
“How to approve orphanages?” → Guidance for admin tasks
“How to view reports?” → Instructions for transparency and analytics
Fallback AI responses

For any question not predefined, the chatbot uses OpenAI GPT-4o-mini to generate friendly and helpful answers.

   🛠 How to Use
Navigate to the Chatbot widget on the homepage or dashboard.
Type your question or issue into the chatbox.
The assistant responds instantly with either:
A preset answer for common questions, or
A smart AI response for anything else.

## 📝 Environment Variables

Create a `.env` file in the project root for production settings:

```env
SECRET_KEY=your-secret-key
DEBUG=False
GOOGLE_MAPS_API_KEY=your-google-maps-api-key
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-password
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
TWILIO_PHONE_NUMBER=your-twilio-number
```

## 🔧 Configuration

### Google Maps Integration
1. Get an API key from [Google Cloud Console](https://console.cloud.google.com/)
2. Add it to your `.env` file or `settings.py`
3. The maps will automatically display orphanage locations

### Email Notifications
Update the email settings in `settings.py`:
```python
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

### SMS Notifications (Optional)
Configure Twilio in `settings.py`:
```python
TWILIO_ACCOUNT_SID = 'your-sid'
TWILIO_AUTH_TOKEN = 'your-token'
TWILIO_PHONE_NUMBER = 'your-number'
```

## 🧪 Testing

Run the Django test suite:
```bash
python manage.py test
```

## 🚀 Deployment

For production deployment:

1. **Set DEBUG = False** in settings.py
2. **Use a production database** (PostgreSQL recommended)
3. **Configure static files**:
   ```bash
   python manage.py collectstatic
   ```
4. **Use a production WSGI server** (gunicorn, uWSGI)
5. **Set up a reverse proxy** (nginx, Apache)

## 📊 Database Models

### Accounts
- **Donor**: Custom user model with donor-specific fields
- **AdminUser**: Admin profile linking to donors

### Orphanages
- **Orphanage**: Orphanage information and location
- **OrphanageUser**: Links users to specific orphanages
- **Need**: Items posted by orphanages

### Donations
- **Donation**: Tracks donations from donors
- **Notification**: User notifications
- **TransparencyReport**: Impact reports from orphanages

### AI Chatbot
- **AI chatbot**: Will help people to understand how to donate to several orphanages


## 🤝 Contributing

Contributions are welcome! Please fork the repository and create a pull request.

## 📄 License

Licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ❤️ Mission

To create a transparent, secure, and community-driven platform that connects generous donors with children's homes—helping every contribution make a real impact.

---

**Made with 💖 By Erick Monyancha to bring hope and support to children in need.**
