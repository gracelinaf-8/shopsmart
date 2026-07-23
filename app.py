"""
ShopMart - Flask backend
=========================
A simple e-commerce site with:
  - Home page & product catalog (separate pages)
  - Cart + Checkout + Order confirmation (mock payment)
  - An AI chat assistant widget (/api/chat)

Run instructions are in README.md. This file has NO localhost binding
hardcoded for production - see the __main__ block and README for
deployment (Render / Railway / PythonAnywhere) so you get a shareable link.
"""

import os
import random
import string
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, session, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "shopmart-dev-secret-change-me")

# ---------------------------------------------------------------------------
# 1. PRODUCT CATALOG (in-memory - swap for a real DB like SQLite/Postgres later)
# ---------------------------------------------------------------------------
PRODUCTS = [
    {
        "id": 1,
        "name": "Wireless Bluetooth Headphones",
        "category": "Electronics",
        "price": 2499,
        "old_price": 3999,
        "rating": 4.3,
        "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&q=80",
        "description": "Over-ear wireless headphones with 30-hour battery life, deep bass, and noise isolation.",
    },
    {
        "id": 2,
        "name": "Smart Fitness Watch",
        "category": "Electronics",
        "price": 3299,
        "old_price": 4999,
        "rating": 4.1,
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600&q=80",
        "description": "Track heart rate, steps, sleep and workouts. Water resistant with a 7-day battery.",
    },
    {
        "id": 3,
        "name": "Men's Running Sneakers",
        "category": "Fashion",
        "price": 1799,
        "old_price": 2599,
        "rating": 4.4,
        "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80",
        "description": "Lightweight, breathable running shoes with cushioned soles for all-day comfort.",
    },
    {
        "id": 4,
        "name": "Classic Leather Backpack",
        "category": "Fashion",
        "price": 2199,
        "old_price": 2999,
        "rating": 4.6,
        "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=600&q=80",
        "description": "Durable vegan-leather backpack with a padded 15-inch laptop compartment.",
    },
    {
        "id": 5,
        "name": "Stainless Steel Water Bottle",
        "category": "Home & Kitchen",
        "price": 499,
        "old_price": 799,
        "rating": 4.7,
        "image": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=600&q=80",
        "description": "Double-wall insulated bottle keeps drinks cold for 24 hours, hot for 12. 1L capacity.",
    },
    {
        "id": 6,
        "name": "Portable Bluetooth Speaker",
        "category": "Electronics",
        "price": 1599,
        "old_price": 2299,
        "rating": 4.2,
        "image": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=600&q=80",
        "description": "Compact speaker with rich sound, IPX7 waterproofing, and 12-hour playtime.",
    },
    {
        "id": 7,
        "name": "Cotton Casual Shirt",
        "category": "Fashion",
        "price": 899,
        "old_price": 1499,
        "rating": 4.0,
        "image": "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?w=600&q=80",
        "description": "100% breathable cotton shirt, regular fit, machine washable, available in multiple colors.",
    },
    {
        "id": 8,
        "name": "Non-Stick Cookware Set (5 pcs)",
        "category": "Home & Kitchen",
        "price": 2799,
        "old_price": 3999,
        "rating": 4.5,
        "image": "https://images.unsplash.com/photo-1584990347449-a5d9f800a783?w=600&q=80",
        "description": "5-piece induction-friendly non-stick cookware set with heat-resistant handles.",
    },
]


def get_product(pid):
    return next((p for p in PRODUCTS if p["id"] == pid), None)


def get_cart_items():
    cart = session.get("cart", {})
    items = []
    total = 0
    for pid_str, qty in cart.items():
        product = get_product(int(pid_str))
        if product:
            subtotal = product["price"] * qty
            total += subtotal
            items.append({**product, "qty": qty, "subtotal": subtotal})
    return items, total


# ---------------------------------------------------------------------------
# 2. PAGE ROUTES
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    featured = PRODUCTS[:4]
    return render_template("index.html", featured=featured)


@app.route("/products")
def products():
    category = request.args.get("category")
    items = PRODUCTS if not category else [p for p in PRODUCTS if p["category"] == category]
    categories = sorted(set(p["category"] for p in PRODUCTS))
    return render_template("products.html", products=items, categories=categories, active_category=category)


@app.route("/product/<int:pid>")
def product_detail(pid):
    product = get_product(pid)
    if not product:
        return "Product not found", 404
    related = [p for p in PRODUCTS if p["category"] == product["category"] and p["id"] != pid][:3]
    return render_template("product_detail.html", product=product, related=related)


@app.route("/add-to-cart/<int:pid>", methods=["POST"])
def add_to_cart(pid):
    qty = int(request.form.get("qty", 1))
    cart = session.get("cart", {})
    key = str(pid)
    cart[key] = cart.get(key, 0) + qty
    session["cart"] = cart
    return redirect(url_for("cart_view"))


@app.route("/cart")
def cart_view():
    items, total = get_cart_items()
    return render_template("cart.html", items=items, total=total)


@app.route("/update-cart/<int:pid>", methods=["POST"])
def update_cart(pid):
    action = request.form.get("action")
    cart = session.get("cart", {})
    key = str(pid)
    if key in cart:
        if action == "increase":
            cart[key] += 1
        elif action == "decrease":
            cart[key] -= 1
            if cart[key] <= 0:
                del cart[key]
        elif action == "remove":
            del cart[key]
    session["cart"] = cart
    return redirect(url_for("cart_view"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, total = get_cart_items()
    if not items:
        return redirect(url_for("products"))

    if request.method == "POST":
        name = request.form.get("name")
        address = request.form.get("address")
        city = request.form.get("city")
        pincode = request.form.get("pincode")
        phone = request.form.get("phone")
        payment_method = request.form.get("payment_method")

        order_id = "SM" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
        order = {
            "order_id": order_id,
            "name": name,
            "address": address,
            "city": city,
            "pincode": pincode,
            "phone": phone,
            "payment_method": payment_method,
            "products": items,
            "total": total,
            "date": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }
        session["last_order"] = order
        session["cart"] = {}  # empty the cart after order is placed
        return redirect(url_for("order_confirmation"))

    return render_template("checkout.html", items=items, total=total)


@app.route("/order-confirmation")
def order_confirmation():
    order = session.get("last_order")
    if not order:
        return redirect(url_for("home"))
    return render_template("order_confirmation.html", order=order)


# ---------------------------------------------------------------------------
# 3. AI CHAT ASSISTANT API
# ---------------------------------------------------------------------------
def generate_ai_reply(message):
    """
    Rule-based assistant that works out of the box with NO API key needed.

    To upgrade this to a real LLM (Claude), replace the body of this
    function with a call to the Anthropic API, e.g.:

        import anthropic
        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=300,
            messages=[{"role": "user", "content": message}],
        )
        return response.content[0].text

    (Requires `pip install anthropic` and an ANTHROPIC_API_KEY env var.)
    """
    text = message.lower().strip()

    if any(word in text for word in ["hello", "hi", "hey"]):
        return "Hi there! 👋 I'm ShopMart's AI assistant. Ask me about products, prices, orders, or shipping!"

    if "price" in text or "cost" in text or "₹" in text:
        return ("All our prices are shown in Indian Rupees (₹) on the product page. "
                "Browse the Products page for current deals and discounts.")

    if "delivery" in text or "shipping" in text:
        return "We offer free delivery on orders above ₹999. Standard delivery takes 3-5 business days."

    if "payment" in text or "pay" in text:
        return "We accept UPI, Credit/Debit Cards, and Cash on Delivery (COD) at checkout."

    if "order" in text and ("track" in text or "status" in text):
        return "You can view your last order summary on the Order Confirmation page right after checkout."

    if "return" in text or "refund" in text:
        return "We offer easy 7-day returns on all products. Refunds are processed within 5-7 business days."

    if "cancel" in text:
        return "To cancel an order, please contact our support team with your Order ID within 24 hours of placing it."

    if "recommend" in text or "suggest" in text or "best" in text:
        top = max(PRODUCTS, key=lambda p: p["rating"])
        return f"Based on customer ratings, I'd recommend the '{top['name']}' — it's rated {top['rating']}/5!"

    if "thank" in text:
        return "You're welcome! Happy shopping at ShopMart 🛍️"

    return ("I can help with product info, pricing, delivery, payments, and returns. "
            "Could you tell me a bit more about what you're looking for?")


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")
    if not message.strip():
        return jsonify({"reply": "Please type a message so I can help you!"}), 400
    reply = generate_ai_reply(message)
    return jsonify({"reply": reply})


# ---------------------------------------------------------------------------
# 4. ENTRY POINT
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Host 0.0.0.0 + PORT env var so this runs correctly on cloud platforms
    # (Render, Railway, PythonAnywhere, etc.) instead of only localhost.
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
