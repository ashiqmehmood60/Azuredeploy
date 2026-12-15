from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("expenses.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                payment_method TEXT NOT NULL DEFAULT 'Cash',
                notes TEXT DEFAULT ''
            )
        """)

@app.route("/")
def dashboard():
    with get_db() as conn:
        total = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses").fetchone()[0]
        count = conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        month_total = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE strftime('%Y-%m', expense_date) = ?",
            (date.today().strftime("%Y-%m"),)
        ).fetchone()[0]
        recent = conn.execute(
            "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC LIMIT 5"
        ).fetchall()
        categories = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses GROUP BY category ORDER BY total DESC"
        ).fetchall()
    return render_template("dashboard.html", total=total, count=count,
                           month_total=month_total, recent=recent, categories=categories)

@app.route("/add", methods=["GET", "POST"])
def add_expense():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        payment_method = request.form.get("payment_method", "Cash")
        expense_date = request.form.get("expense_date", "")
        notes = request.form.get("notes", "").strip()
        try:
            amount = float(request.form.get("amount", "0"))
            if not title or not category or amount <= 0 or not expense_date:
                raise ValueError
        except ValueError:
            flash("Please enter a title, category, valid positive amount, and date.", "error")
            return render_template("add_expense.html", today=date.today().isoformat())
        with get_db() as conn:
            conn.execute(
                "INSERT INTO expenses (title, amount, category, expense_date, payment_method, notes) VALUES (?, ?, ?, ?, ?, ?)",
                (title, amount, category, expense_date, payment_method, notes)
            )
        flash("Expense saved successfully.", "success")
        return redirect(url_for("history"))
    return render_template("add_expense.html", today=date.today().isoformat())

@app.route("/history")
def history():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    query = "SELECT * FROM expenses WHERE 1=1"
    params = []
    if search:
        query += " AND (title LIKE ? OR notes LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    if category:
        query += " AND category = ?"
        params.append(category)
    query += " ORDER BY expense_date DESC, id DESC"
    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
        categories = conn.execute("SELECT DISTINCT category FROM expenses ORDER BY category").fetchall()
    return render_template("history.html", expenses=rows, categories=categories,
                           search=search, selected_category=category)

@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    with get_db() as conn:
        conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    flash("Expense deleted.", "success")
    return redirect(url_for("history"))

@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    with get_db() as conn:
        expense = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        if expense is None:
            flash("Expense not found.", "error")
            return redirect(url_for("history"))
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            category = request.form.get("category", "").strip()
            payment_method = request.form.get("payment_method", "Cash")
            expense_date = request.form.get("expense_date", "")
            notes = request.form.get("notes", "").strip()
            try:
                amount = float(request.form.get("amount", "0"))
                if not title or not category or amount <= 0 or not expense_date:
                    raise ValueError
            except ValueError:
                flash("Please complete all required fields with a valid amount.", "error")
                return render_template("add_expense.html", expense=expense, today=date.today().isoformat())
            conn.execute("""UPDATE expenses SET title=?, amount=?, category=?, expense_date=?,
                            payment_method=?, notes=? WHERE id=?""",
                         (title, amount, category, expense_date, payment_method, notes, expense_id))
            flash("Expense updated.", "success")
            return redirect(url_for("history"))
    return render_template("add_expense.html", expense=expense, today=date.today().isoformat())

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
