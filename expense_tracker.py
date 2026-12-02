"""
Smart Student Expense Tracker and Budget Planner
Course: Computational Thinking and Programming (2026CSAE100)
Group project - Milestone 2

Run: python expense_tracker.py
Optional chart support: pip install -r requirements.txt
"""

import csv
import os
from datetime import datetime
from collections import defaultdict

EXPENSE_FILE = "expenses.csv"
BUDGET_FILE = "budget.txt"
DATE_FORMAT = "%Y-%m-%d"
CATEGORIES = ["Food", "Transport", "Study", "Entertainment", "Shopping", "Other"]


def load_expenses():
    """Read saved expenses from the CSV file."""
    expenses = []
    if os.path.exists(EXPENSE_FILE):
        try:
            with open(EXPENSE_FILE, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        expenses.append({
                            "date": row["date"],
                            "category": row["category"],
                            "amount": float(row["amount"]),
                            "note": row["note"]
                        })
                    except (ValueError, KeyError):
                        continue
        except OSError:
            print("Could not read the expense file.")
    return expenses


def save_expenses(expenses):
    """Save all expenses to the CSV file."""
    try:
        with open(EXPENSE_FILE, "w", newline="", encoding="utf-8") as file:
            fields = ["date", "category", "amount", "note"]
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            for expense in expenses:
                writer.writerow(expense)
    except OSError:
        print("Could not save expenses. Check folder permissions.")


def load_budget():
    if os.path.exists(BUDGET_FILE):
        try:
            with open(BUDGET_FILE, "r", encoding="utf-8") as file:
                return float(file.read().strip())
        except (ValueError, OSError):
            return 0.0
    return 0.0


def save_budget(budget):
    with open(BUDGET_FILE, "w", encoding="utf-8") as file:
        file.write(str(budget))


def get_amount(prompt):
    while True:
        try:
            amount = float(input(prompt))
            if amount <= 0:
                print("Amount must be greater than zero.")
            else:
                return amount
        except ValueError:
            print("Please enter a valid number.")


def get_date():
    while True:
        value = input("Date (YYYY-MM-DD, press Enter for today): ").strip()
        if value == "":
            return datetime.today().strftime(DATE_FORMAT)
        try:
            datetime.strptime(value, DATE_FORMAT)
            return value
        except ValueError:
            print("Invalid date. Example: 2026-11-30")


def add_expense(expenses):
    print("\n--- Add Expense ---")
    amount = get_amount("Amount (₹): ")
    print("Categories:", ", ".join(CATEGORIES))
    category = input("Category: ").strip().title()
    if category not in CATEGORIES:
        category = "Other"
        print("Unknown category. Saved under Other.")
    date = get_date()
    note = input("Short description: ").strip()
    expenses.append({"date": date, "category": category,
                     "amount": amount, "note": note})
    save_expenses(expenses)
    print("Expense added successfully!")
    check_alerts(expenses, load_budget())


def view_expenses(expenses):
    print("\n--- All Expenses ---")
    if not expenses:
        print("No expenses recorded yet.")
        return
    print(f"{'No.':<5}{'Date':<13}{'Category':<18}{'Amount (₹)':<14}Description")
    print("-" * 68)
    for i, item in enumerate(expenses, start=1):
        print(f"{i:<5}{item['date']:<13}{item['category']:<18}"
              f"{item['amount']:<14.2f}{item['note']}")


def edit_delete_expense(expenses):
    if not expenses:
        print("No expenses available to edit or delete.")
        return
    view_expenses(expenses)
    try:
        number = int(input("Enter expense number: "))
        if number < 1 or number > len(expenses):
            print("Invalid expense number.")
            return
    except ValueError:
        print("Please enter a valid number.")
        return

    choice = input("Type E to edit or D to delete: ").strip().upper()
    index = number - 1
    if choice == "D":
        removed = expenses.pop(index)
        print("Deleted:", removed["category"], "-", removed["amount"])
    elif choice == "E":
        item = expenses[index]
        print("Press Enter to keep the existing value.")
        amount = input(f"Amount [{item['amount']}]: ").strip()
        if amount:
            try:
                new_amount = float(amount)
                if new_amount <= 0:
                    print("Amount must be positive. Keeping old amount.")
                else:
                    item["amount"] = new_amount
            except ValueError:
                print("Invalid amount. Keeping old amount.")
        category = input(f"Category [{item['category']}]: ").strip().title()
        if category:
            item["category"] = category if category in CATEGORIES else "Other"
        date = input(f"Date [{item['date']}]: ").strip()
        if date:
            try:
                datetime.strptime(date, DATE_FORMAT)
                item["date"] = date
            except ValueError:
                print("Invalid date. Keeping old date.")
        note = input(f"Description [{item['note']}]: ").strip()
        if note:
            item["note"] = note
        print("Expense updated.")
    else:
        print("No changes made.")
    save_expenses(expenses)


def set_budget():
    print("\n--- Set Monthly Budget ---")
    budget = get_amount("Enter your monthly budget (₹): ")
    save_budget(budget)
    print(f"Monthly budget saved: ₹{budget:.2f}")


def calculate_summary(expenses):
    month = datetime.today().strftime("%Y-%m")
    monthly = [item for item in expenses if item["date"].startswith(month)]
    total = sum(item["amount"] for item in monthly)
    by_category = defaultdict(float)
    for item in monthly:
        by_category[item["category"]] += item["amount"]
    budget = load_budget()
    remaining = budget - total

    print(f"\n--- Summary for {datetime.today().strftime('%B %Y')} ---")
    print(f"Monthly budget : ₹{budget:.2f}")
    print(f"Total spending: ₹{total:.2f}")
    print(f"Remaining     : ₹{remaining:.2f}")
    if by_category:
        print("\nCategory-wise spending:")
        for category, amount in sorted(by_category.items()):
            print(f"  {category:<18} ₹{amount:.2f}")
    else:
        print("No expenses for this month.")
    check_alerts(expenses, budget)


def check_alerts(expenses, budget):
    if budget <= 0:
        return
    month = datetime.today().strftime("%Y-%m")
    total = sum(item["amount"] for item in expenses
                if item["date"].startswith(month))
    percentage = (total / budget) * 100
    if percentage >= 100:
        print("ALERT: You have crossed your monthly budget!")
    elif percentage >= 80:
        print(f"WARNING: You have used {percentage:.1f}% of your budget.")


def show_chart(expenses):
    month = datetime.today().strftime("%Y-%m")
    totals = defaultdict(float)
    for item in expenses:
        if item["date"].startswith(month):
            totals[item["category"]] += item["amount"]
    if not totals:
        print("No current-month expenses to display.")
        return
    try:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(8, 5))
        plt.bar(totals.keys(), totals.values())
        plt.title("Monthly Spending by Category")
        plt.xlabel("Category")
        plt.ylabel("Amount (₹)")
        plt.tight_layout()
        plt.savefig("monthly_spending_chart.png")
        print("Chart saved as monthly_spending_chart.png")
        plt.show()
    except ImportError:
        print("Matplotlib is not installed. Run: pip install -r requirements.txt")


def main():
    expenses = load_expenses()
    while True:
        print("\n==========================================")
        print(" SMART STUDENT EXPENSE TRACKER")
        print("==========================================")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Edit / Delete Expense")
        print("4. Set Monthly Budget")
        print("5. Monthly Summary")
        print("6. Spending Chart")
        print("7. Exit")
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            edit_delete_expense(expenses)
        elif choice == "4":
            set_budget()
        elif choice == "5":
            calculate_summary(expenses)
        elif choice == "6":
            show_chart(expenses)
        elif choice == "7":
            save_expenses(expenses)
            print("Thank you for using the Expense Tracker. Goodbye!")
            break
        else:
            print("Invalid choice. Please select from 1 to 7.")


if __name__ == "__main__":
    main()
