from flask import Flask, render_template, session, jsonify, redirect, url_for, request
import requests

app = Flask(__name__)
app.secret_key = "store_flask_secret"


API_URL = "https://fakestoreapi.com/products"

@app.route('/')
def index():
    products = requests.get(API_URL).json()
    favorites = session.get('favorites', [])
    return render_template('index.html', products=products)

@app.route('/aboutus')
def about():
    return render_template('aboutus.html')

@app.route('/product/<int:product_id>')
def product_detail(product_id):

    LIMIT = 8

    # Ambil produk yang diklik
    product = requests.get(f"{API_URL}/{product_id}").json()

    # Ambil semua produk
    all_products = requests.get(API_URL).json()

    # Filter produk kategori sama (kecuali produk itu sendiri)
    related_products = [
        p for p in all_products
        if p['category'] == product['category'] and p['id'] != product['id']
    ][:10]  # ambil max 4

    if len(related_products) < LIMIT:
        tambahan = [
            p for p in all_products
            if p['id'] != product['id']
            and p not in related_products
        ]
        related_products += tambahan[:LIMIT - len(related_products)]

    return render_template(
        'detail.html',
        product=product,
        related_products=related_products
    )

@app.route('/add-to-cart/<int:product_id>')
def add_to_cart(product_id):
    product = requests.get(f"{API_URL}/{product_id}").json()

    cart = session.get('cart', [])

    # Cegah duplikat
    for item in cart:
        if item['id'] == product['id']:
            item['qty'] += 1
            session['cart'] = cart
            return redirect(url_for('cart'))

    cart.append({
        "id": product['id'],
        "title": product['title'],
        "price": product['price'],
        "image": product['image'],
        "qty": 1
    })

    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/update-cart/<int:product_id>/<string:action>')
def update_cart(product_id, action):
    cart = session.get('cart', [])

    for item in cart:
        if item['id'] == product_id:
            if action == 'plus':
                item['qty'] += 1
            elif action == 'minus':
                item['qty'] -= 1
                if item['qty'] <= 0:
                    cart.remove(item)
            break

    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/remove-cart/<int:product_id>')
def remove_cart(product_id):
    cart = session.get('cart', [])
    cart = [item for item in cart if item['id'] != product_id]
    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/cart')
def cart():
    cart = session.get('cart', [])

    for item in cart:
        item['price'] = float(item['price'])  
        item['qty'] = item.get('qty', 1)

    subtotal = 0.0
    tax = 0.0
    shipping_cost = 0.0
    grand_total = 0.0

    if cart:
        subtotal = sum(
            item['price'] * item['qty']
            for item in cart
        )
        TAX_RATE = 0.10
        tax = subtotal * TAX_RATE

        shipping_cost = 15.00
        grand_total = subtotal + tax + shipping_cost

    return render_template(
        'cart.html',
        cart=cart,
        subtotal=subtotal,
        tax=tax,
        shipping_cost=shipping_cost,
        grand_total=grand_total
    )


@app.route('/add-to-favorite/<int:product_id>')
def add_to_favorite(product_id):
    product = requests.get(f"{API_URL}/{product_id}").json()
    
    favorites = session.get('favorites', [])

    for item in favorites:
        if item['id'] == product['id']:
            return redirect(url_for('favorites'))

    favorites.append({
        "id": product['id'],
        "title": product['title'],
        "price": product['price'],
        "image": product['image']
    })

    session['favorites'] = favorites
    return redirect(url_for('favorites'))


@app.route('/remove-favorite/<int:product_id>')
def remove_favorite(product_id):
    favorites = session.get('favorites', [])
    favorites = [item for item in favorites if item['id'] != product_id]
    session['favorites'] = favorites
    return redirect(url_for('favorites'))

@app.route('/favorites')
def favorites():
    favorites = session.get('favorites', [])
    return render_template('favorites.html', favorites=favorites)

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()

    if not query:
        return redirect(url_for('home'))

    # contoh: ambil produk dari API
    products = requests.get(API_URL).json()

    # filter produk
    results = [
        p for p in products
        if query in p['title'].lower()
    ]

    return render_template(
        'search_results.html',
        query=query,
        products=results
    )


if __name__ == '__main__':
    app.run(debug=True)
