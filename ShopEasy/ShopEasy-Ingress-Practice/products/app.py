
from flask import Flask, jsonify

app = Flask(__name__)

PRODUCTS = [
    {"id": 1, "name": "Laptop", "price_inr": 55000},
    {"id": 2, "name": "Mobile", "price_inr": 25000},
    {"id": 3, "name": "Headphones", "price_inr": 2000},
]

@app.get("/")
@app.get("/products")
def products():
    items = "".join(
        f"<li>{p['name']} — ₹{p['price_inr']:,}</li>"
        for p in PRODUCTS
    )

    return f"""
    <!doctype html>
    <html>
      <head>
        <title>ShopEasy Products</title>
      </head>
      <body>
        <h1>ShopEasy Product Catalogue</h1>
        <ul>{items}</ul>
        <a href="/">Home</a> |
        <a href="/cart">Cart</a>
        <p><small>Served by the products microservice.</small></p>
      </body>
    </html>
    """

@app.get("/api/products")
def products_api():
    return jsonify(PRODUCTS)

@app.get("/health")
def health():
    return jsonify(status="healthy", service="products"), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
