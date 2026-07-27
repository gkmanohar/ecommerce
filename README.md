# 🛒 ManoharCart — Django E-Commerce Platform

A full-featured e-commerce site built with Django, styled with a premium
Tailwind CDN + GSAP theme (maroon/cream palette, glass nav, motion-curtain
intro, iconify icons).

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install django pillow

# 2. Run migrations
python manage.py migrate

# 3. Seed demo products & categories
python manage.py seed_data

# 4. Create admin user
python manage.py createsuperuser

# 5. Start server
python manage.py runserver
```

Visit: http://127.0.0.1:8000

Django admin: http://127.0.0.1:8000/admin
In-app product admin (custom, superuser-only): http://127.0.0.1:8000/product-admin/

## 🏗️ Features

### User Features
- 🏠 **Homepage** — hero, featured products, deals, new arrivals, animated WebGL/particle background
- 🔍 **Search & Filter** — search by name, filter by category and price range, multiple sort options
- 📦 **Product Detail Pages** — image, ratings, reviews count, related products
- 🛒 **Shopping Cart** — add/remove/update quantities, AJAX real-time updates, live cart badge
- ❤️ **Wishlist** — save products for later, AJAX toggle
- 💳 **Checkout** — address, phone, multiple payment methods (COD / UPI / Card / **PayPal Sandbox**)
- 📋 **Order History** — track all orders with status
- 👤 **User Profile** — dashboard with order/wishlist/cart stats
- 🔐 **Authentication** — register, login, logout

### Admin Features
- Full Django admin panel
- Custom in-app **Product Admin** — searchable table, stats bar (total/active/featured/low-stock),
  live image + rating preview on the product form, activate/deactivate, feature/unfeature, delete with confirm modal
- Manage products, categories, orders, users
- Change order status (pending → confirmed → shipped → delivered)

## 📁 Project Structure

```
ecom_build/
├── core/                        # Django project settings
│   ├── settings.py
│   └── urls.py
├── store/                       # Main app
│   ├── models.py                # Category, Product, Cart, Order, Wishlist
│   ├── views.py                 # All view functions
│   ├── urls.py                  # URL routing
│   ├── admin.py                 # Django admin configuration
│   ├── context_processors.py    # Cart count in navbar
│   ├── templates/store/
│   │   ├── base.html            # Shared shell: nav, footer, motion curtain
│   │   ├── home.html            # Homepage (standalone, WebGL hero)
│   │   ├── product_list.html    # Browse/search products
│   │   ├── product_detail.html  # Product page
│   │   ├── cart.html            # Shopping cart
│   │   ├── checkout.html        # Checkout + PayPal
│   │   ├── orders.html          # Order history
│   │   ├── order_success.html
│   │   ├── wishlist.html
│   │   ├── login.html / register.html / profile.html
│   │   ├── admin/
│   │   │   ├── products.html    # Custom product admin table
│   │   │   └── product_form.html
│   │   └── partials/
│   │       └── product_card.html
│   └── management/commands/seed_data.py
├── media/                        # User-uploaded images
└── db.sqlite3                    # Database
```

## 🎨 Design

- **Syne** (display) + **Plus Jakarta Sans** (body) typography
- Maroon/cream palette — `#7A1F2B` primary, `#3A0E15` secondary, `#D4A054` gold accent, `#FDF6EC` background
- Every page shares a rounded, framed cream "card" shell over a dark ambient gradient background (see `base.html`)
- `iconify-icon` glyph set (Solar icon pack) throughout
- GSAP-powered motion curtain intro + nav entrance animation
- AJAX cart/wishlist updates (no page reload), toast notifications
- Responsive with Tailwind utility classes (CDN build — no build step required)

## 🛠️ Tech Stack

- **Backend**: Django 4.x, Python 3.x
- **Database**: SQLite (swap to PostgreSQL for production)
- **Frontend**: Tailwind CSS (CDN), GSAP, iconify-icon, vanilla JS — no bundler/build step
- **Payments**: PayPal Sandbox (client-side JS SDK + server-side create-order/capture views)
- **Fonts**: Google Fonts (Syne + Plus Jakarta Sans)

## ☁️ Deploying (Railway — fastest path)

The project is deploy-ready: `Procfile`, `requirements.txt`, `runtime.txt`, and
env-var-driven settings (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DATABASE_URL`,
`PAYPAL_*`) are already in place. Locally, nothing changes — no env vars set
means it still runs on sqlite exactly like before.

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-repo-url>
   git push -u origin main
   ```
   (`.gitignore` already excludes `db.sqlite3`, `media/`, `staticfiles/`, `.env`.)

2. **Create the Railway project** — [railway.app](https://railway.app) → sign in
   with GitHub → *New Project* → *Deploy from GitHub repo* → pick this repo.

3. **Add Postgres** — in the same Railway project: *New* → *Database* →
   *Add PostgreSQL*. Railway auto-injects `DATABASE_URL` into your app service.

4. **Set environment variables** on the app service (Railway → Variables tab):
   ```
   SECRET_KEY=<generate a fresh random string>
   DEBUG=False
   ALLOWED_HOSTS=<yourapp>.up.railway.app
   PAYPAL_CLIENT_ID=<your sandbox or live client id>
   PAYPAL_CLIENT_SECRET=<your sandbox or live secret>
   PAYPAL_MODE=sandbox
   ```
   Generate a `SECRET_KEY` locally with:
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

5. **Run migrations + seed data + create an admin** — open Railway's shell for
   the service (or use the Railway CLI: `railway run bash`) and run:
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   python manage.py seed_data
   python manage.py createsuperuser
   ```

6. **Deploy** — Railway builds and deploys automatically on every push (it
   detects `Procfile`/`requirements.txt` and runs `gunicorn core.wsgi`). Your
   app is live at `https://<yourapp>.up.railway.app` immediately; add a custom
   domain from the same Variables/Settings tab whenever you're ready.

**Notes**
- Static files are served by **whitenoise** (already wired into `MIDDLEWARE` +
  `STATICFILES_STORAGE`) — no separate nginx/CDN needed to get started.
- Railway's filesystem is ephemeral, so anything written to `MEDIA_ROOT` at
  runtime (user-uploaded images) won't survive a redeploy. Product images in
  this project are stored as external `image_url` strings by default, so this
  only matters if you later add real file uploads — move those to S3/Cloudinary
  when you do.
- Render.com works the same way with this exact repo (Procfile +
  requirements.txt) if you'd rather use that instead of Railway.



- Tailwind is loaded via the CDN script (`cdn.tailwindcss.com`) for zero-build simplicity — fine for
  a project like this, but swap to a compiled Tailwind build before a production deploy for performance.
- `base.html` still carries a compatibility CSS block (`.hero`, `.product-card`, `.cat-grid`, etc.) used
  by `home.html` and the product-card partial — don't remove those classes without checking every page
  that references them.
