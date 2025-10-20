# Childrens-Home-Donation-Web-app
A web app connecting donors with children’s homes and orphanages. It enables item or fund donations, tracks requests, and offers Google Maps integration, secure authentication, and notifications—making donation management simple, transparent, and impactful for vulnerable children.


# 🏠 Children's Home Donation Web App (Django)

A web-based donation platform built with **Django** to connect **donors** with **children’s homes and orphanages**. It simplifies giving by allowing donors to contribute items or funds, while orphanages can request and track donations in real time.

---

## 🌟 Features

* 🗺️ **Google Maps Integration** — Locate nearby orphanages.
* 🔐 **User Authentication** — Secure registration and login for donors and recipients.
* 💸 **Donation Tracking** — Manage and monitor donations with transparency.
* ✉️ **Email & SMS Alerts** — Get real-time updates on donation status.
* ⏰ **Reminders** — Schedule recurring donations.
* 📊 **Admin Dashboard** — Manage users, orphanages, and reports efficiently.

---

## 🧰 Tech Stack

* **Framework:** Django (Python)
* **Frontend:** HTML, CSS, JavaScript
* **Database:** SQLite / PostgreSQL / MySQL
* **APIs:** Google Maps API, Twilio / Email API
* **Task Queue (optional):** Celery + Redis for background notifications

---

## 🚀 Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/yourusername/childrens-home-donation.git
   cd childrens-home-donation
   ```

2. Create a virtual environment and activate it:

   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set up your environment variables (`.env` file for API keys, DB credentials, etc.).

5. Apply migrations and run the development server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

6. Visit **[http://127.0.0.1:8000](http://127.0.0.1:8000)** to explore the app.

---

## 🧑‍🤝‍🧑 How It Works

1. Donors create an account and choose an orphanage to support.
2. Orphanages post requests for items or funds.
3. Donors make contributions, and both parties receive status updates.
4. The system tracks progress and sends notifications automatically.

---

## ❤️ Mission

To create a transparent, secure, and community-driven platform that connects generous donors with children’s homes—helping every contribution make a real impact.

---

## 📄 License

Licensed under the **MIT License** — feel free to use and enhance it.

---

**Made with 💖 using Django to bring hope and support to children in need.**
