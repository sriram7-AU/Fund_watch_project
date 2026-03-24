# 📈 FundWatch – Mutual Fund Tracker & SIP Planner

A simple, functional web app built with **Flask + Bootstrap + jQuery** for tracking and planning Indian mutual fund investments.

## 🚀 Features
- 🏠 Landing Page with key features
- 🔐 User Registration & Login (SQLite database)
- 📊 Dashboard with SIP plan overview
- 🔍 Fund Explorer with Category/Risk/Sort filters
- ⚖️ Side-by-side Fund Comparison (up to 3 funds)
- 📅 SIP Goal Planner & Calculator

## 🛠 Technologies Used
- **Backend**: Python, Flask, SQLite
- **Frontend**: HTML5, Bootstrap 5, jQuery 3
- **Templating**: Jinja2

## 📁 Project Structure
```
fundwatch/
├── app.py                 # Flask main file
├── requirements.txt
├── fundwatch.db           # SQLite database (auto-created)
├── static/
│   ├── css/main.css
│   └── js/main.js
└── templates/
    ├── base.html
    ├── index.html
    ├── login.html
    ├── dashboard.html
    ├── funds.html
    ├── compare.html
    └── sip.html
```

## ⚙️ Setup & Run

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open your browser at: **http://127.0.0.1:5000**

## 📝 Notes
- Fund data is pre-loaded and simulated for educational purposes.
- Not financial advice.
