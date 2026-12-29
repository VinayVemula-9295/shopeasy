from flask import Flask, jsonify

app = Flask(__name__)

@app.get("/")
def home():
    return """
    <!doctype html>
    <html>
      <head><title>ShopEasy</title></head>
      <body>
        <h1>Welcome to ShopEasy</h1>
        <p>Your simple online shopping demo.</p>
        <nav>
          <a href="/products">Browse products</a> |
          <a href="/cart">View cart</a>
        </nav>
        <p><small>Served by the frontend microservice.</small></p>
      </body>
    </html>
    """

@app.get("/health")
def health():
    return jsonify(status="healthy", service="frontend"), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
