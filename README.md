# ShopMart — Full-Stack E-Commerce Demo with AI Assistant

## 1. Project Overview

ShopMart is a small e-commerce web app built with:
- **Backend:** Python + Flask (`app.py`)
- **Frontend:** HTML (Jinja2 templates) + CSS + vanilla JS
- **AI Assistant:** A chat widget on every page, backed by `/api/chat`

**Pages / Features**
| Page | Route | Description |
|---|---|---|
| Home | `/` | Hero banner + featured products |
| Products | `/products` | Full catalog, filterable by category |
| Product Detail | `/product/<id>` | Single product with image, price (₹), add to cart |
| Cart | `/cart` | View/update quantities, remove items |
| Checkout | `/checkout` | Shipping form + payment method (UPI / Card / COD) |
| Order Confirmation | `/order-confirmation` | Order summary with a generated Order ID |
| AI Chat API | `/api/chat` (POST) | Returns an assistant reply as JSON |

All prices are shown in **Indian Rupees (₹)**.

### About the AI assistant
Out of the box, `generate_ai_reply()` in `app.py` is a lightweight rule-based
assistant (no API key needed) that answers questions about pricing, delivery,
payments, returns, and recommendations — enough to demonstrate a real
human↔AI chat interaction.

**To upgrade it to a real LLM (Claude):**
```bash
pip install anthropic
```
Then replace the body of `generate_ai_reply()` with:
```python
import anthropic
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=300,
    messages=[{"role": "user", "content": message}],
)
return response.content[0].text
```
and set the `ANTHROPIC_API_KEY` environment variable on your hosting platform.

### Payment
This is a **mock payment flow** — it collects payment method (UPI/Card/COD)
and shipping details, generates an Order ID, and shows a confirmation page.
No real money is processed. To take real payments, integrate a gateway such
as Razorpay or Stripe in the `checkout()` route.

---

## 2. Project Structure
```
shopmart/
├── app.py                 # Flask backend (all routes + chat logic)
├── requirements.txt       # Python dependencies
├── Procfile                # For cloud deployment (gunicorn)
├── templates/
│   ├── base.html           # Shared layout, navbar, footer, chat widget
│   ├── index.html          # Home page
│   ├── products.html       # Product listing page
│   ├── product_detail.html # Single product page
│   ├── cart.html
│   ├── checkout.html
│   └── order_confirmation.html
└── static/
    ├── css/style.css
    └── js/chat.js
```

---

## 3. Running It Yourself (before deploying)
```bash
pip install -r requirements.txt
python app.py
```
This starts the server on `0.0.0.0:$PORT` (default port 10000) so it's
deployment-ready — no code changes needed between your machine and the cloud.

---

## 4. Deploying to Get a Shareable Link (no localhost)

### Option A: Render.com (recommended, free tier available)
1. Push this `shopmart/` folder to a **GitHub repository**.
2. Go to https://render.com → New → **Web Service**.
3. Connect your GitHub repo.
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Environment Variable (optional):** `SECRET_KEY` = any random string
5. Click **Deploy**. Render gives you a live URL like
   `https://shopmart.onrender.com` — share that link with anyone.

### Option B: Railway.app
1. Push the folder to GitHub.
2. Go to https://railway.app → New Project → Deploy from GitHub repo.
3. Railway auto-detects the `Procfile` and deploys.
4. Under **Settings → Networking**, click **Generate Domain** to get a
   public link.

### Option C: PythonAnywhere (simple, good for beginners)
1. Sign up at https://www.pythonanywhere.com.
2. Upload the `shopmart/` folder (or clone via GitHub) using their **Files** tab or a Bash console:
   ```bash
   git clone <your-repo-url>
   pip install --user -r shopmart/requirements.txt
   ```
3. Go to the **Web** tab → **Add a new web app** → choose **Flask**.
4. Point the WSGI configuration file's `app` import to your `app.py`
   (PythonAnywhere's setup wizard walks you through this).
5. Reload the web app — you'll get a link like
   `https://yourusername.pythonanywhere.com`.

### Option D: Fly.io / Vercel / Google Cloud Run
Any platform that supports Python + Flask via a `Procfile` or `gunicorn`
start command will work the same way — push to GitHub, connect the repo,
deploy, and you'll receive a public HTTPS URL to share.

---

## 5. Notes & Next Steps
- Products are stored in-memory in `PRODUCTS` (in `app.py`) — swap this for
  a real database (SQLite/PostgreSQL) if you want persistence across
  restarts.
- The cart uses Flask **sessions** (cookie-based) — fine for a demo, but for
  production consider a database-backed cart tied to user accounts/login.
- Add real payment processing (Razorpay/Stripe) inside the `checkout()`
  route in `app.py` when you're ready to accept real transactions.
