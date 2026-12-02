# JewelDesk – Jewellery Management System

A full-stack web app for a retail jewellery shop: a multi-page storefront, an owner dashboard, live gold and silver rate-based pricing, customer accounts, and an AI jewellery stylist.

Built for **Nav Durga Jewellers, Hisua, Bihar**.

## Features

**Storefront**
- Multi-page React site with an animated intro, scroll-driven sections and a mobile-first layout
- Collection browsing, product pages, cart and checkout
- Today's gold and silver rates, plus a price estimator (weight, purity, making charges)
- Story and visit-us pages, and a WhatsApp enquiry button

**Customer accounts**
- Register, log in and log out with token authentication
- Forgot-password flow: a single-use, time-limited reset link is emailed to the registered address
- Account page with order history and profile editing
- Rate limiting on login, register and reset endpoints

**AI jewellery stylist**
- Understands budgets and wishes in English, Hindi and Hinglish (for example "50 hazar ka gold necklace for shaadi")
- Shortlists in-stock pieces priced at today's rate
- Optional Google Gemini integration for friendlier wording. Without an API key it runs on built-in rules.

**Owner dashboard**
- Staff-only login at `/#/owner`
- Manage products, stock, rates, orders and enquiries

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 19, React Router 7 (HashRouter), Vite, plain CSS, lucide-react icons |
| Backend | Django 5.2, Django REST Framework, django-cors-headers |
| Database | SQLite |
| Auth | DRF token authentication, Django password-reset tokens |
| Email | Django SMTP (Gmail app password supported) |
| AI | Google Gemini (optional), rule-based fallback |
| Testing | Django test runner (53 tests), Playwright for browser checks |
| Hosting | PythonAnywhere (backend) and Netlify (frontend) |

## Project structure

```
shop/
├── config/          Django settings and URLs
├── store/           Models, API views, account views, AI stylist, tests
├── media/           Uploaded product photos
├── frontend/        React app (src/pages, src/components, src/services)
├── requirements.txt
├── SETUP.md         Detailed local setup
└── DEPLOY.md        Free deployment guide
```

## Run locally

You need Python 3.10+ and Node.js 18+.

**Backend**

```bash
python -m venv venv
# Windows: venv\Scripts\activate      Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser      # this is your owner login
python manage.py runserver 8001
```

**Frontend** (in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open the address Vite prints (usually http://localhost:5173).

To test on a phone on the same Wi-Fi, run `npm run dev -- --host` and open the Network address.

### Tests

```bash
python manage.py test
```

## Configuration

All settings are optional for local use. Set them as environment variables.

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Required when `DEBUG` is off |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP login for real password-reset emails |
| `FRONTEND_URL` | Base address used to build reset links |
| `GEMINI_API_KEY` | Turns on AI-written stylist replies |
| `VITE_API_URL` | Backend address baked into the frontend build |

Without email settings, the reset link is printed in the backend terminal for testing.

## Deployment

See [DEPLOY.md](DEPLOY.md) for the free setup using PythonAnywhere and Netlify.

## Notes

- Add `db.sqlite3`, `venv/`, `node_modules/` and `frontend/dist/` to `.gitignore` before pushing.
- Never commit your SMTP password or Gemini key.
