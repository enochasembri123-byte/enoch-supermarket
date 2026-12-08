from flask import Flask, render_template_string, request, session, redirect, url_for
import datetime, json, os

app = Flask(__name__)
app.secret_key = "supermarket123"

# --- Data File ---
ORDERS_FILE = "orders.json"
if not os.path.exists(ORDERS_FILE):
    open(ORDERS_FILE,"w").write("[]")

def load_orders():
    try:
        return json.load(open(ORDERS_FILE))
    except:
        return []

def save_order(order):
    orders = load_orders()
    orders.append(order)
    json.dump(orders, open(ORDERS_FILE,"w"), indent=2)

PRODUCTS = [
    {"id":101, "name":"Rice (1kg)", "price":65, "stock":100, "img":"🍚", "cat":"Food"},
    {"id":102, "name":"Wheat Flour (1kg)", "price":45, "stock":100, "img":"🌾", "cat":"Food"},
    {"id":103, "name":"Sugar (1kg)", "price":50, "stock":80, "img":"🍬", "cat":"Food"},
    {"id":104, "name":"Milk (1L)", "price":60, "stock":50, "img":"🥛", "cat":"Dairy"},
    {"id":105, "name":"Eggs (12 pcs)", "price":90, "stock":40, "img":"🥚", "cat":"Dairy"},
    {"id":106, "name":"Cooking Oil (1L)", "price":150, "stock":60, "img":"🫙", "cat":"Food"},
    {"id":107, "name":"Tea Powder (250g)", "price":120, "stock":70, "img":"🍵", "cat":"Drinks"},
    {"id":108, "name":"Bread Loaf", "price":40, "stock":30, "img":"🍞", "cat":"Bakery"},
    {"id":109, "name":"Butter (500g)", "price":250, "stock":25, "img":"🧈", "cat":"Dairy"},
    {"id":110, "name":"Detergent (1kg)", "price":180, "stock":45, "img":"🧴", "cat":"Household"},
]

HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Enoch Supermarket</title>
<style>
*{box-sizing:border-box;font-family:Arial} body<div style="background:#FFCC00; padding:15px; text-align:center; font-weight:bold; font-size:18px;">
  Pay with MTN MoMo: 0596329003 - Enoch Asembri Delali<br>
  <a href="https://wa.me/233596329003" style="color:black;">Click here to WhatsApp to confirm your order 📱</a>
</div>{margin:0;background:#f1f5f9}
header{background:#0f766e;color:white;padding:15px;display:flex;justify-content:space-between;flex-wrap:wrap}
header a{color:white;text-decoration:none;font-weight:bold;margin-left:10px}
.search{padding:12px;text-align:center;background:white}
.search input{width:70%;max-width:400px;padding:10px;border-radius:20px;border:1px solid #ddd}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px;padding:15px}
.card{background:white;border-radius:12px;padding:12px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.1)}
.card .img{font-size:50px} .price{color:#0f766e;font-weight:bold;font-size:18px}
button{background:#0f766e;color:white;border:0;padding:8px 14px;border-radius:8px;cursor:pointer}
.cart{background:white;margin:15px;padding:15px;border-radius:12px}
input,select{padding:10px;width:100%;margin:5px 0;border:1px solid #ddd;border-radius:8px}
table{width:100%} td{padding:6px;border-bottom:1px solid #eee}
</style></head><body>
<header><div>🛒 <b>ENOCH SUPERMARKET</b></
<div style="background:#FFCC00; padding:15px; text-align:center; font-weight:bold; font-size:18px;">
  Pay with MTN MoMo: 0596329003 - Enoch Asembri Delali<br>
  <a href="https://wa.me/233596329003" style="color:black;">Click here to WhatsApp to confirm your order 📱</a>
</div>div>
<div>Hi, {{user}} | <a href="/">Shop</a> | <a href="/admin">Admin</a> | <a href="/orders">Orders ({{order_count}})</a> | <a href="/logout">Logout</a></div></header>
<div class="search"><form method="get" action="/"><input name="q" value="{{q}}" placeholder="🔍 Search Rice, Milk, Oil..."><button>Search</button></form>
<br><small><a href="/?cat=All">All</a> | <a href="/?cat=Food">Food</a> | <a href="/?cat=Dairy">Dairy</a> | <a href="/?cat=Bakery">Bakery</a> | <a href="/?cat=Drinks">Drinks</a> | <a href="/?cat=Household">Household</a></small></div>
<div class="grid">{% for p in products %}
<div class="card"><div class="img">{{p.img}}</div><b>{{p.name}}</b><br><small>{{p.cat}} | ID {{p.id}} | Stock {{p.stock}}</small><br><div class="price">GHS {{p.price}}</div><br>
<form method="post" action="/add"><input type="hidden" name="id" value="{{p.id}}"><button>Add to Cart +</button></form></div>
{% endfor %}</div><div style="background:#FFCC00; padding:20px; text-align:center; border:2px solid black; margin:10px;">
  <h3>💰 PAY WITH MTN MoMo</h3>
  <p>Pay to: <b>0596329003 - Enoch Asembri Delali</b></p>
  <label>Enter Your MoMo Number:</label><br>
  <input type="tel" placeholder="e.g. 0591234567" style="padding:12px; font-size:18px; width:80%; text-align:center;"><br><br>
  <button onclick="alert('Payment request sent! Dial *170# to approve payment to Enoch Asembri Delali')" style="background:green; color:white; padding:15px 30px; font-size:18px; font-weight:bold; border:none; border-radius:8px;">PAY NOW</button>
  <p>After paying, WhatsApp receipt to <b>0596329003</b></p>
</div>
<div class="cart"><h3>🧾 Cart & Checkout</h3>
{% if cart_items %}<table>{% for i in cart_items %}<tr><td>{{i.name}} x {{i.qty}}</td><td>GHS {{i.total}}</td><td><a href="/remove/{{i.id}}">Remove</a></td></tr>{% endfor %}</table>
<p>Subtotal: GHS {{sub}}<br>Discount: GHS {{disc}}<br>Tax (5%): GHS {{tax}}<br><b>TOTAL: GHS {{total}}</b></p>
<form method="post" action="/checkout"><select name="method"><option>Cash</option><option>Card</option><option>Mobile Money</option></select>
<input name="paid" placeholder="Cash Paid (leave empty for Card/MoMo)"><input name="phone" placeholder="MoMo / Card Number">
<button style="width:100%;padding:12px;font-size:16px">Checkout</button></form>
{% else %}<p>Cart is empty.</p>{% endif %}
{% if receipt %}<hr><div style="border:2px dashed #0f766e;padding:12px">{{receipt|safe}}</div>{% endif %}</div>
</body></html>
"""

LOGIN = """
<h2 style="text-align:center;font-family:Arial">🛒 Enoch Supermarket - Login</h2>
<p style="text-align:center">Admin: <b>admin</b> / <b>1234</b><br>Cashier: <b>cashier</b> / <b>1234</b></p>
<form method="post" style="max-width:300px;margin:auto">
<input name="user" placeholder="Username" required><br><br>
<input name="pass" type="password" placeholder="Password" required><br><br>
<button style="width:100%;padding:12px;background:#0f766e;color:white;border:0;border-radius:8px">Login</button></form>
"""

ADMIN = """
<h2 style="font-family:Arial;text-align:center">⚙️ Admin Dashboard</h2>
<p style="text-align:center"><a href="/">Back to Shop</a> | <a href="/orders">View All Orders</a> | <a href="/logout">Logout</a></p>
<div style="max-width:600px;margin:auto;font-family:Arial">
<h3>Add New Product</h3>
<form method="post">
<input name="name" placeholder="Product Name e.g. Milo 500g" required>
<input name="price" type="number" step="0.01" placeholder="Price GHS" required>
<input name="stock" type="number" placeholder="Stock" required>
<select name="cat"><option>Food</option><option>Dairy</option><option>Bakery</option><option>Drinks</option><option>Household</option></select>
<select name="img"><option>🍚</option><option>🥛</option><option>🍞</option><option>🧴</option><option>🍫</option><option>🥤</option><option>🍎</option><option>🧃</option></select>
<button style="width:100%;padding:12px;background:#0f766e;color:white;border:0;border-radius:8px">Add Product</button>
</form>
<hr><h3>Current Products ({{count}})</h3>
<table border="1" cellpadding="8" style="width:100%;border-collapse:collapse">
<tr><th>ID</th><th>Name</th><th>Price</th><th>Stock</th><th>Action</th></tr>
{% for p in products %}<tr><td>{{p.id}}</td><td>{{p.img}} {{p.name}}</td><td>GHS {{p.price}}</td><td>{{p.stock}}</td><td><a href="/delete/{{p.id}}" onclick="return confirm('Delete?')">Delete</a></td></tr>{% endfor %}
</table>
</div>
"""

ORDERS_PAGE = """
<h2 style="font-family:Arial;text-align:center">📦 All Orders - Saved to orders.json</h2>
<p style="text-align:center"><a href="/">Shop</a> | <a href="/admin">Admin</a></p>
<p style="text-align:center"><b>Total Orders: {{count}} | Total Sales: GHS {{total_sales}}</b></p>
<div style="max-width:700px;margin:auto;font-family:Arial">
{% for o in orders %}
<div style="border:1px solid #ddd;padding:12px;margin:10px;border-radius:8px">
<b>Order #{{loop.index}} - {{o.date}}</b><br>Cashier: {{o.cashier}} | Payment: {{o.method}}<br>
{% for i in o['items'] %}{{i.name}} x {{i.qty}} = GHS {{i.total}}<br>{% endfor %}
<hr>Subtotal: GHS {{o.sub}} | Discount: GHS {{o.disc}} | Tax: GHS {{o.tax}}<br><b>TOTAL: GHS {{o.total}} | Paid: GHS {{o.paid}} | Change: GHS {{o.change}}</b>
</div>
{% endfor %}
{% if not orders %}<p>No orders yet.</p>{% endif %}
</div>
"""

def calc():
    cart = session.get("cart", {})
    items=[]; sub=0
    for pid, qty in cart.items():
        p = next((x for x in PRODUCTS if x["id"]==int(pid)), None)
        if p:
            tot=p["price"]*qty; sub+=tot
            items.append({"id":p["id"],"name":p["name"],"qty":qty,"total":round(tot,2)})
    disc = sub*0.10 if sub>5000 else 0
    tax = (sub-disc)*0.05; total = sub-disc+tax
    return items, round(sub,2), round(disc,2), round(tax,2), round(total,2)

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=request.form["user"]; p=request.form["pass"]
        if (u=="admin" and p=="1234") or (u=="cashier" and p=="1234"):
            session["user"]=u; session["cart"]={}; session["role"]="admin" if u=="admin" else "cashier"
            return redirect(url_for("home"))
        return "Wrong! Use admin/1234 or cashier/1234 <a href='/login'>Try again</a>"
    return LOGIN

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("login"))

@app.route("/")
def home():
    if "user" not in session: return redirect(url_for("login"))
    q=request.args.get("q","").lower(); cat=request.args.get("cat","All")
    prods=PRODUCTS
    if q: prods=[p for p in prods if q in p["name"].lower()]
    if cat!="All": prods=[p for p in prods if p["cat"]==cat]
    items,sub,disc,tax,total=calc()
    return render_template_string(HTML, products=prods, user=session["user"], cart_items=items,
        sub=sub,disc=disc,tax=tax,total=total,q=request.args.get("q",""), receipt=session.pop("receipt",None), order_count=len(load_orders()))

@app.route("/add", methods=["POST"])
def add():
    pid=request.form["id"]; cart=session.get("cart",{}); cart[pid]=cart.get(pid,0)+1; session["cart"]=cart
    return redirect(url_for("home"))

@app.route("/remove/<pid>")
def remove(pid):
    cart=session.get("cart",{}); cart.pop(pid,None); session["cart"]=cart
    return redirect(url_for("home"))

@app.route("/admin", methods=["GET","POST"])
def admin():
    if "user" not in session: return redirect(url_for("login"))
    if session.get("role")!="admin": return "Only Admin can access! Login as admin/1234 <a href='/login'>Login</a>"
    if request.method=="POST":
        new_id = max([p["id"] for p in PRODUCTS])+1 if PRODUCTS else 101
        PRODUCTS.append({"id":new_id,"name":request.form["name"],"price":float(request.form["price"]),"stock":int(request.form["stock"]),"img":request.form["img"],"cat":request.form["cat"]})
        return redirect(url_for("admin"))
    return render_template_string(ADMIN, products=PRODUCTS, count=len(PRODUCTS))

@app.route("/delete/<int:pid>")
def delete(pid):
    global PRODUCTS
    if session.get("role")!="admin": return "Admin only!"
    PRODUCTS=[p for p in PRODUCTS if p["id"]!=pid]
    return redirect(url_for("admin"))

@app.route("/orders")
def orders():
    if "user" not in session: return redirect(url_for("login"))
    ords=load_orders()
    total_sales=round(sum(o["total"] for o in ords),2)
    return render_template_string(ORDERS_PAGE, orders=ords, count=len(ords), total_sales=total_sales)

@app.route("/checkout", methods=["POST"])
def checkout():
    items,sub,disc,tax,total=calc()
    if not items: return redirect(url_for("home"))
    method=request.form["method"]; paid_str=request.form["paid"]; phone=request.form["phone"]
    if method=="Cash":
        try: paid=float(paid_str)
        except: return "Enter Cash Paid! <a href='/'>Back</a>"
        if paid<total: return f"Insufficient! Total GHS {total} <a href='/'>Back</a>"
        change=paid-total
    else:
        if len(phone)<10: return "Enter valid MoMo/Card number! <a href='/'>Back</a>"
        paid=total; change=0
    now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    order={"date":now,"cashier":session["user"],"method":method,"items":items,"sub":sub,"disc":disc,"tax":tax,"total":total,"paid":paid,"change":round(change,2)}
    save_order(order)  # SAVED TO orders.json
    receipt=f"<h3>RECEIPT - SAVED!</h3>{now}<br>Cashier: {session['user']}<br>Payment: {method}<hr>"
    for i in items: receipt+=f"{i['name']} x {i['qty']} = GHS {i['total']}<br>"
    receipt+=f"<hr>Subtotal: GHS {sub}<br>Discount: GHS {disc}<br>Tax: GHS {tax}<br><b>TOTAL: GHS {total}</b><br>Paid: GHS {paid}<br>Change: GHS {round(change,2)}<br>Order saved to orders.json!"
    session["cart"]={}; session["receipt"]=receipt
    return redirect(url_for("home"))
if __name__=="__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
