from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'fundwatch_secret_2024'

DB_PATH = 'fundwatch.db'

# ── Preloaded Indian Mutual Funds ──────────────────────────────────────────────
MUTUAL_FUNDS = [
    {
        "id": 1, "name": "Mirae Asset Large Cap Fund",
        "category": "Large Cap", "risk": "Moderate",
        "nav": 98.45, "1y": 14.2, "3y": 18.5, "5y": 16.8,
        "min_sip": 1000, "aum": "38,500 Cr", "expense": 0.54,
        "fund_house": "Mirae Asset"
    },
    {
        "id": 2, "name": "Axis Bluechip Fund",
        "category": "Large Cap", "risk": "Moderate",
        "nav": 54.12, "1y": 12.8, "3y": 16.2, "5y": 15.4,
        "min_sip": 500, "aum": "32,200 Cr", "expense": 0.61,
        "fund_house": "Axis"
    },
    {
        "id": 3, "name": "Parag Parikh Flexi Cap Fund",
        "category": "Flexi Cap", "risk": "Moderate",
        "nav": 72.33, "1y": 21.4, "3y": 22.1, "5y": 20.3,
        "min_sip": 1000, "aum": "52,800 Cr", "expense": 0.63,
        "fund_house": "PPFAS"
    },
    {
        "id": 4, "name": "SBI Small Cap Fund",
        "category": "Small Cap", "risk": "High",
        "nav": 142.67, "1y": 28.6, "3y": 31.2, "5y": 26.8,
        "min_sip": 500, "aum": "22,400 Cr", "expense": 0.74,
        "fund_house": "SBI"
    },
    {
        "id": 5, "name": "Nippon India Small Cap Fund",
        "category": "Small Cap", "risk": "High",
        "nav": 166.88, "1y": 32.1, "3y": 35.4, "5y": 29.7,
        "min_sip": 100, "aum": "46,200 Cr", "expense": 0.68,
        "fund_house": "Nippon"
    },
    {
        "id": 6, "name": "HDFC Mid-Cap Opportunities Fund",
        "category": "Mid Cap", "risk": "Moderately High",
        "nav": 118.54, "1y": 24.3, "3y": 27.8, "5y": 22.1,
        "min_sip": 100, "aum": "58,900 Cr", "expense": 0.79,
        "fund_house": "HDFC"
    },
    {
        "id": 7, "name": "Kotak Equity Opportunities Fund",
        "category": "Mid Cap", "risk": "Moderately High",
        "nav": 256.32, "1y": 22.7, "3y": 25.3, "5y": 20.9,
        "min_sip": 1000, "aum": "18,700 Cr", "expense": 0.42,
        "fund_house": "Kotak"
    },
    {
        "id": 8, "name": "ICICI Prudential Balanced Advantage Fund",
        "category": "Hybrid", "risk": "Moderate",
        "nav": 58.77, "1y": 11.4, "3y": 14.6, "5y": 13.2,
        "min_sip": 100, "aum": "55,600 Cr", "expense": 0.88,
        "fund_house": "ICICI Prudential"
    },
    {
        "id": 9, "name": "ELSS Tax Saver - Quant",
        "category": "ELSS", "risk": "High",
        "nav": 312.40, "1y": 35.2, "3y": 38.6, "5y": 31.4,
        "min_sip": 500, "aum": "8,900 Cr", "expense": 0.58,
        "fund_house": "Quant"
    },
    {
        "id": 10, "name": "Aditya Birla SL Liquid Fund",
        "category": "Debt", "risk": "Low",
        "nav": 402.15, "1y": 7.2, "3y": 6.8, "5y": 6.5,
        "min_sip": 1000, "aum": "41,200 Cr", "expense": 0.21,
        "fund_house": "Aditya Birla"
    },
    {
        "id": 11, "name": "UTI Nifty 50 Index Fund",
        "category": "Index", "risk": "Moderate",
        "nav": 132.60, "1y": 13.8, "3y": 17.4, "5y": 15.9,
        "min_sip": 500, "aum": "15,800 Cr", "expense": 0.20,
        "fund_house": "UTI"
    },
    {
        "id": 12, "name": "Motilal Oswal Midcap Fund",
        "category": "Mid Cap", "risk": "Moderately High",
        "nav": 88.90, "1y": 30.5, "3y": 29.8, "5y": 24.2,
        "min_sip": 500, "aum": "12,400 Cr", "expense": 0.66,
        "fund_house": "Motilal Oswal"
    },
]

# ── DB Setup ───────────────────────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS sip_plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        goal_name TEXT NOT NULL,
        target_amount REAL NOT NULL,
        years INTEGER NOT NULL,
        monthly_sip REAL NOT NULL,
        expected_return REAL NOT NULL,
        fund_category TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    conn.commit()
    conn.close()

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ── Routes ─────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE email=? AND password=?',
                            (email, hash_pw(password))).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            flash('Welcome back, ' + user['name'] + '!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        try:
            conn = get_db()
            conn.execute('INSERT INTO users (name, email, password) VALUES (?,?,?)',
                         (name, email, hash_pw(password)))
            conn.commit()
            conn.close()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered.', 'danger')
    return render_template('login.html', register=True)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    plans = conn.execute('SELECT * FROM sip_plans WHERE user_id=? ORDER BY created_at DESC',
                         (session['user_id'],)).fetchall()
    conn.close()
    top_funds = sorted(MUTUAL_FUNDS, key=lambda x: x['1y'], reverse=True)[:4]
    return render_template('dashboard.html', plans=plans, top_funds=top_funds)

@app.route('/funds')
def funds():
    category = request.args.get('category', 'All')
    risk = request.args.get('risk', 'All')
    sort_by = request.args.get('sort', '1y')

    filtered = MUTUAL_FUNDS[:]
    if category != 'All':
        filtered = [f for f in filtered if f['category'] == category]
    if risk != 'All':
        filtered = [f for f in filtered if f['risk'] == risk]
    if sort_by in ('1y', '3y', '5y', 'nav'):
        filtered.sort(key=lambda x: x[sort_by], reverse=True)

    categories = ['All'] + sorted(set(f['category'] for f in MUTUAL_FUNDS))
    risks = ['All', 'Low', 'Moderate', 'Moderately High', 'High']
    return render_template('funds.html', funds=filtered, categories=categories,
                           risks=risks, sel_cat=category, sel_risk=risk, sort_by=sort_by)

@app.route('/compare')
def compare():
    return render_template('compare.html', funds=MUTUAL_FUNDS)

@app.route('/api/compare', methods=['POST'])
def api_compare():
    ids = request.json.get('ids', [])
    selected = [f for f in MUTUAL_FUNDS if f['id'] in ids]
    return jsonify(selected)

@app.route('/sip', methods=['GET', 'POST'])
def sip():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    result = None
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'calculate':
            target = float(request.form.get('target_amount', 0))
            years = int(request.form.get('years', 1))
            ret = float(request.form.get('expected_return', 12))
            monthly_rate = ret / 100 / 12
            months = years * 12
            if monthly_rate > 0:
                monthly_sip = target * monthly_rate / ((1 + monthly_rate) ** months - 1)
            else:
                monthly_sip = target / months
            total_invested = monthly_sip * months
            total_gain = target - total_invested
            result = {
                'monthly_sip': round(monthly_sip, 2),
                'total_invested': round(total_invested, 2),
                'total_gain': round(total_gain, 2),
                'target': target,
                'years': years,
                'ret': ret
            }
        elif action == 'save':
            goal_name = request.form.get('goal_name', 'My Goal')
            target = float(request.form.get('target_amount', 0))
            years = int(request.form.get('years', 1))
            ret = float(request.form.get('expected_return', 12))
            monthly_sip = float(request.form.get('monthly_sip', 0))
            fund_category = request.form.get('fund_category', 'Large Cap')
            conn = get_db()
            conn.execute('''INSERT INTO sip_plans
                (user_id, goal_name, target_amount, years, monthly_sip, expected_return, fund_category)
                VALUES (?,?,?,?,?,?,?)''',
                (session['user_id'], goal_name, target, years, monthly_sip, ret, fund_category))
            conn.commit()
            conn.close()
            flash('SIP Plan saved to your dashboard!', 'success')
            return redirect(url_for('dashboard'))
    return render_template('sip.html', result=result, funds=MUTUAL_FUNDS)

@app.route('/delete_plan/<int:plan_id>', methods=['POST'])
def delete_plan(plan_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    conn.execute('DELETE FROM sip_plans WHERE id=? AND user_id=?', (plan_id, session['user_id']))
    conn.commit()
    conn.close()
    flash('Plan deleted.', 'info')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
