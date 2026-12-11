
import json
import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DATA_FILE = "data.json"


# 1. Read saved budget and expenses from data.json
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"budget": 0.0, "expenses": []}
    with open(DATA_FILE, "r") as file:
        return json.load(file)


# 2. Save updated budget and expenses back to data.json
def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


# Main dashboard page
@app.get("/")
def home():
    data = load_data()
    budget = data["budget"]
    expenses = data["expenses"]

    # Python math for the cards
    total_spent = sum(item["amount"] for item in expenses)
    remaining = budget - total_spent

    # Calculate percentages for the progress bar
    if budget > 0:
        percent_used = round(min((total_spent / budget) * 100, 100), 1)
    else:
        percent_used = 0

    return render_template(
        "index.html",
        budget=budget,
        expenses=expenses,
        total_spent=total_spent,
        remaining=remaining,
        percent_used=percent_used,
    )


# Route to update the monthly budget
@app.post("/set-budget")
def set_budget():
    data = load_data()
    data["budget"] = float(request.form.get("budget"))
    save_data(data)
    return redirect(url_for("home"))


# Route to add a new expense
@app.post("/add")
def add_expense():
    data = load_data()
    new_expense = {
        "item": request.form.get("item"),
        "amount": float(request.form.get("amount")),
        "category": request.form.get("category"),
    }
    data["expenses"].append(new_expense)
    save_data(data)
    return redirect(url_for("home"))


# Route to delete expense by list position
@app.get("/delete/<int:index>")
def delete_expense(index):
    data = load_data()
    if 0 <= index < len(data["expenses"]):
        data["expenses"].pop(index)
        save_data(data)
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)