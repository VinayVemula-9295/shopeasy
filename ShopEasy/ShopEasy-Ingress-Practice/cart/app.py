
from flask import Flask, jsonify

app = Flask(__name__)

@app.get("/")
@app.get("/cart")
def cart():
    return """
    <!doctype html>
    <html>
      <head>
        <title>ShopEasy Cart</title>
      </head>
      <body>
        <h1>Your ShopEasy Cart</h1>
        <p>Your cart is currently empty.</p>
        <p>Visit the products page to start shopping.</p>
        <a href="/">Home</a> |
        <a href="/products">Products</a>
        <p><small>Served by the cart microservice.</small></p>
      </body>
    </html>
    """

@app.get("/api/cart")
def cart_api():
    return jsonify(items=[], item_count=0, total_inr=0)

@app.get("/health")
def health():
    return jsonify(status="healthy", service="cart"), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
