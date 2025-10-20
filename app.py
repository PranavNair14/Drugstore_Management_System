from flask import Flask, render_template, request, redirect, url_for, flash
from db_config import get_db_connection

app = Flask(__name__)
app.secret_key = "secret123"   # Required for flash messages


# ---------- HOME PAGE: DISPLAY ALL CUSTOMERS ----------
@app.route('/')
def home():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customer")
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', customers=data)


# ---------- CREATE CUSTOMER ----------
@app.route('/add_customer', methods=['POST'])
def add_customer():
    uid = request.form['uid']
    fname = request.form['fname']
    lname = request.form['lname']
    email = request.form['email']
    address = request.form['address']
    phno = request.form['phno']

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO customer (uid, fname, lname, email, address, phno)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (uid, fname, lname, email, address, phno))
        conn.commit()
        flash("✅ Customer added successfully!")
    except Exception as e:
        conn.rollback()
        flash(f"❌ Error adding customer: {str(e)}")

    cur.close()
    conn.close()
    return redirect(url_for('home'))


# ---------- UPDATE CUSTOMER ----------
@app.route('/update_customer/<uid>', methods=['POST'])
def update_customer(uid):
    fname = request.form['fname']
    lname = request.form['lname']
    email = request.form['email']
    address = request.form['address']
    phno = request.form['phno']

    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE customer
            SET fname=%s, lname=%s, email=%s, address=%s, phno=%s
            WHERE uid=%s
        """, (fname, lname, email, address, phno, uid))
        conn.commit()
        flash("✅ Customer updated successfully!")
    except Exception as e:
        conn.rollback()
        flash(f"❌ Error updating customer: {str(e)}")

    cur.close()
    conn.close()
    return redirect(url_for('home'))


# ---------- DELETE CUSTOMER ----------
@app.route('/delete_customer/<uid>', methods=['POST'])
def delete_customer(uid):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM customer WHERE uid=%s", (uid,))
        conn.commit()
        flash("🗑️ Customer deleted successfully!")
    except Exception as e:
        conn.rollback()
        flash(f"❌ Error deleting customer: {str(e)}")

    cur.close()
    conn.close()
    return redirect(url_for('home'))


# ---------- JOIN QUERY ----------
@app.route('/orders_detailed')
def orders_detailed():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT o.oid, c.fname, p.pname, s.sname, o.quantity, o.price, (o.quantity * o.price) AS total
        FROM orders o
        JOIN customer c ON o.uid = c.uid
        JOIN product p ON o.pid = p.pid
        JOIN seller s ON o.sid = s.sid
    """)
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('orders_detailed.html', orders=data)


# ---------- AGGREGATE QUERY ----------
@app.route('/stock_summary')
def stock_summary():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.sname, SUM(i.quantity) AS total_stock
        FROM inventory i
        JOIN seller s ON i.sid = s.sid
        GROUP BY s.sname
        ORDER BY total_stock DESC
    """)
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('stock_summary.html', stock=data)


# ---------- NESTED QUERY ----------
@app.route('/expensive_products')
def expensive_products():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT pname, price
        FROM product
        WHERE price > (SELECT AVG(price) FROM product)
        ORDER BY price DESC
    """)
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('expensive_products.html', products=data)


# ---------- MAIN ----------
if __name__ == "__main__":
    app.run(debug=True)
