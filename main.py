from dataclasses import dataclass, asdict
from datetime import datetime
import csv
import json
import pandas as pd


# File names
JSON_FILE = "expenses.json"
CSV_FILE = "expenses.csv"


# Lambda functions
calculate_average = lambda total, count: total / count if count else 0
calculate_percentage = lambda spent, budget: (spent / budget) * 100 if budget > 0 else 0


# Dataclass
@dataclass
class Expense:
    expense_id: str
    title: str
    category: str
    amount: float
    expense_date: str
    payment_method: str
    notes: str


# Function to accept a valid amount
def get_amount():
    while True:
        try:
            amount = float(input("Enter Amount (₹): "))
            if amount <= 0:
                print("Amount must be greater than zero.")
            else:
                return amount
        except ValueError:
            print("Invalid input! Enter a valid amount.")


# Function to validate date
def get_date():
    while True:
        expense_date = input("Enter Date (DD-MM-YYYY): ").strip()
        try:
            datetime.strptime(expense_date, "%d-%m-%Y")
            return expense_date
        except ValueError:
            print("Invalid date! Use DD-MM-YYYY format.")


# Function to save expenses in JSON
def save_json(expenses):
    try:
        expense_data = [asdict(expense) for expense in expenses]
        with open(JSON_FILE, "w", encoding="utf-8") as file:
            json.dump(expense_data, file, indent=4)
        print("Expense records saved in JSON successfully!")
    except OSError as error:
        print("Error saving JSON file:", error)


# Function to load expenses from JSON
def load_json():
    try:
        with open(JSON_FILE, "r", encoding="utf-8") as file:
            expense_data = json.load(file)

        expenses = [Expense(**record) for record in expense_data]
        print("Expense records loaded successfully!")
        return expenses

    except FileNotFoundError:
        print("No existing expense file found. Starting new records.")
        return []
    except (json.JSONDecodeError, TypeError, KeyError) as error:
        print("Error reading JSON file:", error)
        return []


# Function to add an expense
def add_expense(expenses):
    print("\n--- ADD EXPENSE DETAILS ---")

    expense_id = input("Enter Expense ID: ").strip()
    if not expense_id:
        print("Expense ID cannot be empty.")
        return

    if any(expense.expense_id == expense_id for expense in expenses):
        print("Expense ID already exists!")
        return

    title = input("Enter Expense Title: ").strip()
    if not title:
        print("Expense title cannot be empty.")
        return

    category = input("Enter Category (Food/Travel/Shopping/Bills/Other): ").strip().title()
    if not category:
        print("Category cannot be empty.")
        return

    amount = get_amount()
    expense_date = get_date()

    payment_method = input("Enter Payment Method (Cash/UPI/Card): ").strip().title()
    if not payment_method:
        payment_method = "Not specified"

    notes = input("Enter Notes (optional): ").strip()

    expense = Expense(
        expense_id,
        title,
        category,
        amount,
        expense_date,
        payment_method,
        notes
    )

    expenses.append(expense)
    save_json(expenses)
    print("\nExpense added successfully!")


# Function to display one expense
def display_expense(expense):
    print("\nExpense ID:", expense.expense_id)
    print("Title:", expense.title)
    print("Category:", expense.category)
    print("Amount: ₹", round(expense.amount, 2))
    print("Date:", expense.expense_date)
    print("Payment Method:", expense.payment_method)
    print("Notes:", expense.notes if expense.notes else "None")
    print("-" * 45)


# Function to view all expenses
def view_expenses(expenses):
    print("\n--- ALL EXPENSE RECORDS ---")
    if not expenses:
        print("No expense records available.")
        return

    for expense in expenses:
        display_expense(expense)


# Function to search an expense
def search_expense(expenses):
    expense_id = input("\nEnter Expense ID to search: ").strip()

    for expense in expenses:
        if expense.expense_id == expense_id:
            print("\nExpense Found!")
            display_expense(expense)
            return

    print("Expense record not found.")


# Function to update an expense
def update_expense(expenses):
    expense_id = input("\nEnter Expense ID to update: ").strip()

    for expense in expenses:
        if expense.expense_id == expense_id:
            print("\nExpense Found! Enter updated details.")
            expense.title = input("Enter New Title: ").strip() or expense.title
            expense.category = input("Enter New Category: ").strip().title() or expense.category

            print("Enter new amount:")
            expense.amount = get_amount()
            expense.expense_date = get_date()

            payment_method = input("Enter New Payment Method: ").strip().title()
            if payment_method:
                expense.payment_method = payment_method

            notes = input("Enter New Notes: ").strip()
            expense.notes = notes

            save_json(expenses)
            print("Expense updated successfully!")
            return

    print("Expense record not found.")


# Function to delete an expense
def delete_expense(expenses):
    expense_id = input("\nEnter Expense ID to delete: ").strip()

    for expense in expenses:
        if expense.expense_id == expense_id:
            expenses.remove(expense)
            save_json(expenses)
            print("Expense deleted successfully!")
            return

    print("Expense record not found.")


# Function to set and check a budget
def budget_tracker(expenses):
    try:
        budget = float(input("\nEnter Monthly Budget (₹): "))
        if budget <= 0:
            print("Budget must be greater than zero.")
            return

        month = input("Enter Month and Year (MM-YYYY): ").strip()
        datetime.strptime(month, "%m-%Y")

        monthly_expenses = [
            expense for expense in expenses
            if datetime.strptime(expense.expense_date, "%d-%m-%Y").strftime("%m-%Y") == month
        ]

        total_spent = sum(expense.amount for expense in monthly_expenses)
        remaining = budget - total_spent
        percentage = calculate_percentage(total_spent, budget)

        print("\n--- MONTHLY BUDGET REPORT ---")
        print("Month:", month)
        print("Monthly Budget: ₹", round(budget, 2))
        print("Total Spent: ₹", round(total_spent, 2))
        print("Remaining Budget: ₹", round(remaining, 2))
        print("Budget Used:", round(percentage, 2), "%")

        if total_spent > budget:
            print("Status: Budget Exceeded!")
        elif total_spent == budget:
            print("Status: Entire Budget Used.")
        else:
            print("Status: Within Budget.")

    except ValueError:
        print("Invalid input! Use a positive budget and MM-YYYY format.")


# Function to display spending summary
def spending_summary(expenses):
    if not expenses:
        print("No expense records available.")
        return

    total_expenses = len(expenses)
    total_spent = sum(expense.amount for expense in expenses)
    average_spending = calculate_average(total_spent, total_expenses)
    highest_expense = max(expenses, key=lambda expense: expense.amount)

    print("\n--- SPENDING SUMMARY ---")
    print("Total Transactions:", total_expenses)
    print("Total Amount Spent: ₹", round(total_spent, 2))
    print("Average Expense: ₹", round(average_spending, 2))
    print("\nHighest Expense:")
    print("Title:", highest_expense.title)
    print("Amount: ₹", round(highest_expense.amount, 2))


# Function to display category-wise spending
def category_summary(expenses):
    if not expenses:
        print("No expense records available.")
        return

    category_totals = {}
    for expense in expenses:
        category_totals[expense.category] = (
            category_totals.get(expense.category, 0) + expense.amount
        )

    print("\n--- CATEGORY-WISE SPENDING ---")
    for category, total in sorted(category_totals.items()):
        print(category, ": ₹", round(total, 2))


# Function to export expenses to CSV
def export_csv(expenses):
    if not expenses:
        print("No expense records available to export.")
        return

    try:
        fieldnames = [
            "Expense_ID", "Title", "Category", "Amount",
            "Expense_Date", "Payment_Method", "Notes"
        ]

        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for expense in expenses:
                writer.writerow({
                    "Expense_ID": expense.expense_id,
                    "Title": expense.title,
                    "Category": expense.category,
                    "Amount": expense.amount,
                    "Expense_Date": expense.expense_date,
                    "Payment_Method": expense.payment_method,
                    "Notes": expense.notes
                })

        print("Expense dataset exported to CSV successfully!")

    except OSError as error:
        print("Error exporting CSV file:", error)


# Function to view CSV dataset using Pandas
def view_csv_dataset():
    try:
        df = pd.read_csv(CSV_FILE)
        print("\n--- EXPENSE DATASET FROM CSV ---")
        print(df)
        print("\nDataset Information:")
        print("Total Records:", len(df))
        print("Total Columns:", len(df.columns))
        print("Column Names:", df.columns.tolist())

    except FileNotFoundError:
        print("CSV file not found. Export the dataset first.")
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        print("Error reading CSV file:", error)


# Function to view JSON dataset using Pandas
def view_json_dataset():
    try:
        df = pd.read_json(JSON_FILE)
        print("\n--- EXPENSE DATASET FROM JSON ---")
        print(df)
        print("\nDataset Information:")
        print("Total Records:", len(df))
        print("Total Columns:", len(df.columns))
        print("Column Names:", df.columns.tolist())

    except FileNotFoundError:
        print("JSON file not found.")
    except (ValueError, TypeError) as error:
        print("Error reading JSON file:", error)


# Main function
def main():
    expenses = load_json()

    while True:
        print("\n" + "=" * 55)
        print("                 SPENDSMART")
        print("          Personal Finance Analytics System")
        print("=" * 55)

        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Search Expense by ID")
        print("4. Update Expense")
        print("5. Delete Expense")
        print("6. Monthly Budget Tracker")
        print("7. Display Spending Summary")
        print("8. Display Category-wise Spending")
        print("9. Export Expense Dataset to CSV")
        print("10. View CSV Dataset using Pandas")
        print("11. View JSON Dataset using Pandas")
        print("12. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            search_expense(expenses)
        elif choice == "4":
            update_expense(expenses)
        elif choice == "5":
            delete_expense(expenses)
        elif choice == "6":
            budget_tracker(expenses)
        elif choice == "7":
            spending_summary(expenses)
        elif choice == "8":
            category_summary(expenses)
        elif choice == "9":
            export_csv(expenses)
        elif choice == "10":
            view_csv_dataset()
        elif choice == "11":
            view_json_dataset()
        elif choice == "12":
            print("\nThank you for using SpendSmart!")
            break
        else:
            print("Invalid choice! Please select 1 to 12.")


# Program execution
if __name__ == "__main__":
    main()
