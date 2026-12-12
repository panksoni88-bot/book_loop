<<<<<<< HEAD
# BookLoop

**BookLoop** is a Django-based secondhand book marketplace and peer-to-peer book exchange platform. Readers can buy and sell pre-loved books, swap books with other members using a dual-confirmation workflow, discover titles with TF-IDF smart search, and track community sustainability impact.

---

## Features

- **Book Marketplace (`books`):** List books for sale with cover images, condition tags (`New`, `Like New`, `Good`, `Fair`), pricing, and location. Filter by keyword, category, author, condition, price range, and sort order.
- **ML Smart Search & Recommendations (`books/ml/book_similarity.py`):** TF-IDF vectorization and cosine similarity (`scikit-learn`) for natural-language book search (live popup modal + dedicated page) and related book recommendations.
- **Peer-to-Peer Book Exchange (`exchanges`):** Propose swaps by offering one of your available books. Includes accept/reject actions and a **dual-confirmation** flow (`requester_confirmed` + `receiver_confirmed`) before marking an exchange `Completed`.
- **Orders & Tracking (`orders`):** Checkout flow with delivery address and status progression (`Pending` → `Confirmed` → `Shipped` → `Delivered` → `Completed`, or `Cancelled`).
- **Verified Buyer Reviews & Wishlist (`books`):** 1–5 star ratings and text reviews restricted to buyers with delivered/completed orders, plus a toggleable personal wishlist.
- **Direct Messaging & Notifications (`messaging`, `core`):** User-to-user chat and in-app unread notification badges.
- **Sustainability & Admin Dashboards (`core`, `/admin/`):** Real-time reuse metrics (`/sustainability/`), a staff analytics dashboard (`/dashboard/`), and a custom-themed Django admin (`/admin/`).
- **Accounts & Auth (`accounts`):** Login/Register modal toggle with a real-time 4-rule password checklist, user profiles, and profile editing.

---

## Tech Stack

- **Backend:** Python, Django (`>=5.2,<6.0`), Django REST Framework (`>=3.15`)
- **ML / Search:** `scikit-learn` (`TfidfVectorizer`, `cosine_similarity`)
- **Media:** `Pillow`
- **Config:** `python-dotenv` (`.env` environment variables)
- **Database:** SQLite (`db.sqlite3` for local development)
- **Frontend:** Django Templates, CSS3, Vanilla JavaScript

---

## Project Structure

```text
MINOR_PROJECT/
├── accounts/        # Registration, login, user profiles
├── bookloop/        # Project settings, root URLs, WSGI/ASGI
├── books/           # Book listings, filters, reviews, wishlist, ML smart search
├── core/            # Home, about, contact, notifications, sustainability & staff dashboards
├── exchanges/       # Peer-to-peer book exchange requests & dual confirmation
├── messaging/       # Buyer/seller direct messaging
├── orders/          # Checkout & order status tracking
├── scripts/         # Standalone helper/check scripts
├── static/          # Global CSS, admin CSS, and JS
├── templates/       # Base layout & custom Django admin templates
├── .env.example     # Environment variable template
├── requirements.txt
└── manage.py
```

---

## Local Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd MINOR_PROJECT
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Copy `.env.example` to `.env` and set your values:
   ```bash
   cp .env.example .env
   ```
   ```env
   DJANGO_SECRET_KEY=replace-with-a-secure-random-secret-key
   DJANGO_DEBUG=True
   DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
   DJANGO_CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000
   ```

5. **Run migrations and start the server**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

6. **Run checks and tests**
   ```bash
   python manage.py check
   python manage.py test
   ```

---

## Authors

Crafted by **Tanisha Narnaware** & **Anshu Malviya**.

=======
# book_loop
BookLoop is a web-based platform designed to make buying, selling, and exchanging books easier and more affordable. It connects book lovers and students, allowing them to discover books, list their own books, and exchange used books with other users.
>>>>>>> b4c111761301eee47462437024bd5a8ca48bdf7c
