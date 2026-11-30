#Personal Budget/Goal Tracker
import json
from datetime import datetime

class InvalidAmountError(Exception):
    """Custom exception raised for invalid Amount data."""
    pass

class Transaction:
    """Represents a single financial transaction (Income or Expense)"""
    def __init__(self, date: str, category: str, amount: float, description: str, t_type: str):
        self.date = date
        self.category = category
        self.amount = amount
        self.description = description
        self.t_type = t_type

    def to_dict(self):
        """Converts transaction object to a dictionary for file saving."""
        return {
            "date": self.date,
            "category": self.category,
            "amount": self.amount,
            "description": self.description,
            "t_type": self.t_type
        }

    def __str__(self):
        if self.t_type == "Income":
            sign = "+"
        else:
            sign = "-"
        return f"[{self.date}] {self.t_type} | {self.category}: {sign}${self.amount:.2f} ({self.description})"

class BudgetTracker:
    """Core manager handling collections of transactions, budgets, and file I/O."""
    def __init__(self, filename="budget_data.json"):
        self.filename = filename
        self.transactions = []
        self.goals = []
        self.monthly_budget_limit = 0.0
        self.categories = {"Income": ["Salary", "Freelance", "Gift"], "Expenses": ["Food", "Rent", "Utilities", "Entertainment"]}
        self.load_data()

    def add_goal(self, name, target_amount):
        """Creates a new goal and adds it to the budget."""
        try:
            target = float(target_amount)
            if target <= 0:
                raise ValueError("Target must be greater than 0")
            new_goal = SavingGoal(name, target)
            self.goals.append(new_goal)
            self.save_data()
            print(f"Success: Savings goal '{name}' created with a target of ${target:.2f}!")
        except ValueError as e:
            print(f"Validation Error: {e}")

    def view_goals(self):
        """Display all saving goals and their progress."""
        if not self.goals:
            print("\nNo goals found yet.")
            return
        print("\n---Saving Goals---")
        for idx, goal in enumerate(self.goals, 1):
            print(f"{idx}, {goal}")

    def contribute_to_goal(self, goal_index_str, amount_str):
        """Adds funds to an existing goal."""
        try:
            idx = int(goal_index_str) - 1
            amount = float(amount_str)
            if 0 <= idx < len(self.goals):
                self.goals[idx].deposit(amount)
                self.save_data()
                print(f"Success: Added ${amount:.2f} to goal '{self.goals[idx].name}'.")
            else:
                print("Error: Invalid goal number entered.")
        except ValueError as e:
            print(f"Error: Please enter valid numbers. ({e}")

    def set_budget_limit(self, limit_str) -> None:
        """Sets the budget limit."""
        try:
            limit = float(limit_str)
            if limit < 0:
                print("Error: Budget limit must be greater than 0")
                return
            self.monthly_budget_limit = limit
            print(f"Monthly budget limit set to ${self.monthly_budget_limit:.2f}.")
        except ValueError:
            print("Error: Invalid budget limit entered.")

    def check_budget_warning(self) -> None:
        if self.monthly_budget_limit <= 0:
            return
        total_expense = sum(tx.amount for tx in self.transactions if tx.t_type == "Expenses")
        if total_expense > self.monthly_budget_limit:
            print(f"WARNING: Your total expenses {total_expense:.2f} exceeds your budget limit of {self.monthly_budget_limit:.2f}.")

    def add_transaction(self, t_type: str, category: str, amount:str, description:str) -> None:
        """
        Validates an adds a new income or expense transaction to the tracker.
        Parameters:
            t_type (str): Either 'Income' or 'Expense'
            category (str): The budget category (ex. 'food', 'salary')
            amount (str): The monetary value as a string for parsing
            description (str): A short message detailing the transaction
        """
        try:
            amt = float(amount)
            if amt <= 0:
                raise InvalidAmountError("Amount must be greater than 0")

            date_str = datetime.today().strftime("%Y-%m-%d %H:%M")
            new_tx = Transaction(date_str, category, amt, description, t_type)
            self.transactions.append(new_tx)
            self.save_data()
            print(f"Success: {t_type} of ${amt:.2f} added under '{category}'.")

            if t_type == "Expense":
                self.check_budget_warning()

        except ValueError:
            print("Error: Invalid numeric format entered for amount.")
        except InvalidAmountError as e:
            print(f"Validation Error: {e}")

    def view_summary(self):
        """Calculate total income, expenses and net balance using dictionaries/loops."""
        total_income = sum(tx.amount for tx in self.transactions if tx.t_type == "Income")
        total_expense = sum(tx.amount for tx in self.transactions if tx.t_type == "Expenses")
        net_balance = total_income - total_expense
        print("\n" + "="*30)
        print("     FINANCIAL SUMMARY     ")
        print("="*30)
        print(f"Total Income: ${total_income:.2f}")
        print(f"Net Expense: ${total_expense:.2f}")
        print(f"Net Balance: ${net_balance:.2f}")
        print("="*30)

    def list_transactions(self):
        """Displays transaction list."""
        if not self.transactions:
            print("\nNo transactions found yet.")
            return

        print("\nTransaction History:")
        for idx, tx in enumerate(self.transactions, 1):
            print(f"{idx}, {tx}")

    def delete_transaction(self, index_str):
        """Deletes transaction specified by index number."""
        try:
            idx = int(index_str) - 1
            if 0 <= idx < len(self.transactions):
                removed = self.transactions.pop(idx)
                self.save_data()
                print(f"Success: Deleting transaction {removed}.")
            else:
                print("Error: Invalid transaction number entered.")
        except ValueError:
            print("Error: Invalid transaction number entered.")

    def search_transaction(self, keyword):
        """Search transaction descriptions and categories."""
        results = [tx for tx in self.transactions if keyword.lower() in tx.description.lower() or keyword.lower() in tx.category.lower()]
        if not results:
            print(f"Sorry, no transaction found matching '{keyword}'.")
            return
        print(f"\n Search Results for '{keyword}'")
        for idx, tx in enumerate(results):
            print(f"{idx}, {tx}")

    def save_data(self):
        """Saves transaction data to JSON file"""
        try:
            data = {
                "transactions": [tx.to_dict() for tx in self.transactions],
                "goals": [g.to_dict() for g in self.goals],
            }
            with open(self.filename, "w") as f:
                json.dump(data, f, indent=4)
        except IOError:
            print("Error: Could not save data to file")

    def load_data(self):
        """Loads existing data from file if available."""
        import os
        import json
        if not os.path.isfile(self.filename):
            return
        try:
            with open(self.filename, "r") as f:
                data = json.load(f)
                if isinstance(data, list):
                    self.transactions = [
                        Transaction(item["date"], item["category"], item["amount"], item["description"], item["t_type"])
                        for item in data
                    ]
                else:
                    self.transactions = [
                        Transaction(item["date"], item["category"], item["amount"], item["description"], item["t_type"])
                        for item in data.get("transactions", [])
                    ]
                    self.goals = [
                        SavingGoal(
                            item.get("name", "Unnamed goal"),
                            item.get("target_amount", 0.0),
                            item.get("current_saved", 0.0),
                        )
                        for item in data.get("goals", []) if isinstance(item, dict)
                    ]
        except (json.JSONDecodeError, IOError):
            print("Error: Could not read existing data file. Starting fresh.")
            self.transactions = []
            self.goals = []

    def export_to_csv(self, filename="budget_export.csv"):
        import csv
        if not self.transactions:
            print("\nNo transactions available to transport.")
            return
        try:
            with open(filename, mode="w", newline="") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(["Date", "Category", "Amount", "Description", "Type"])
                for tx in self.transactions:
                    writer.writerow([tx.date, tx.category, tx.amount, tx.description, tx.t_type])
            print(f"Successfully exported data to {filename}")
        except IOError:
            print("Error: Could not export data to file")

    def advanced_analytics(self):
        if not self.transactions:
            print("\nNo transactions found yet.")
            return
        total_income = sum(tx.amount for tx in self.transactions if "income" in tx.t_type.lower())
        total_expense = sum(tx.amount for tx in self.transactions if "expense" in tx.t_type.lower())
        net_savings = total_income - total_expense

        print("\n    FINANCIAL ANALYTICS     ")
        print(f"Total Lifetime Income: ${total_income:.2f}")
        print(f"Total Lifetime Expense: ${total_expense:.2f}")
        print(f"Net Savings Balance: ${net_savings:.2f}")

        saving_rate = (net_savings / total_income) * 100 if total_income > 0 else 0.0
        print(f"Overall Savings Rate: {saving_rate:.1f}%")

        print("-"*40)

        categories = set(tx.category for tx in self.transactions)
        print("    Breakdown by Category    ")
        for cat in categories:
            cat_total = sum(tx.amount for tx in self.transactions if tx.category == cat)
            print(f"- {cat}: ${cat_total:.2f}")

    def search_transactions(self, keyword: str):
        """
        Search transactions by keyword
        Parameters:
            keyword (str): The search item to match against records
        """
        results = [
            tx for tx in self.transactions
            if keyword.lower() in tx.category.lower() or keyword.lower() in tx.description.lower()
        ]
        if not results:
            print(f"\nNo transactions found matching {keyword}.")

        print(f"\n--- Search Results for {keyword} ---")
        for i, tx in enumerate(results, 1):
            print(f"{i}. {tx.category}: {tx.amount}")
        print("-"*40)

    def withdraw_from_goal(self, index_str: str, amt_str: str) -> None:
        """Handles withdrawing funds from a specific savings goal."""
        try:
            idx = int(index_str) - 1
            if 0 <= idx < len(self.goals):
                success = self.goals[idx].withdraw(amt_str)
                if success:
                    self.save_data()
            else:
                print("Error: Invalid goal number selected.")
        except ValueError:
            print("Error: Please enter a valid goal number.")

    def delete_goal(self, index_str: str) -> None:
        """Deletes a savings goal by its list index."""
        try:
            idx = int(index_str) - 1
            if 0 <= idx < len(self.goals):
                removed = self.goals.pop(idx)
                self.save_data()
                print(f"Success: Deleted savings goal '{removed.name}' (${removed.target_amount:.2f}).")
            else:
                print("Error: Invalid savings goal number.")
        except ValueError:
            print("Error: Please enter a valid number.")

    def reset_all_data(self) -> None:
        """Clears all transactions and goals after user confirmation with strict validation."""
        while True:
            confirm = input(
                "\nAre you sure you want to wipe all data? This cannot be undone! (y/n): ").strip().lower()

            if confirm in ('y', 'yes'):
                self.transactions = []
                self.goals = []
                self.save_data()
                print("\nSuccess: All application data has been wiped. Starting fresh!")
                break
            elif confirm in ('n', 'no'):
                print("\nAction cancelled. Your data is safe!")
                break
            else:
                print("\nError: Invalid input. Please type 'y' for yes or 'n' for no.")


class SavingGoal:
    """Represents a specific financial saving target."""
    def __init__(self, name: str, target_amount: float, current_saved: float= 0.0 ):
        self.name = name
        self.target_amount = target_amount
        self.current_saved = current_saved
    def deposit(self, amount: float):
        """Adds money to the savings goal with validation"""
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than 0")
        self.current_saved += amount
    def get_progress_percentage(self):
        """Calculate the percentage completed towards saving goal."""
        if self.target_amount == 0:
            return 0.0
        return min(100.0, (self.current_saved / self.target_amount) * 100)

    def to_dict(self):
        """Convert goal object to dictionary for JSON saving."""
        return {
            "Name": self.name,
            "Target Amount": self.target_amount,
            "Current Saved": self.current_saved,
        }
    def __str__(self):
        pct = self.get_progress_percentage()
        return f"Goal: {self.name} | Saved: ${self.current_saved:.2f} / ${self.target_amount:.2f} ({pct:.1f}% completed)"

    def withdraw(self, amount_str: str) -> bool:
        """Withdraws money from a savings goal with validation."""
        try:
            amount = float(amount_str)
            if amount <= 0:
                print("Error: Withdrawal amount must be greater than 0.")
                return False
            if amount > self.current_saved:
                print("Error: Cannot withdraw more than the currently saved amount.")
                return False
            self.current_saved -= amount
            print(f"Success: Withdrew ${amount:.2f} from '{self.name}'.")
            return True
        except ValueError:
            print("Error: Please enter a valid number for withdrawal.")
            return False

# Main Code
def main():
    tracker = BudgetTracker("budget_data.json")

    while True:
        print("\n" + "="*40)
        print("     ---PERSONAL BUDGET TRACKER--- ")
        print("="*40)
        print("1. Add Income")
        print("2. Add Expense")
        print("3. View Transaction History")
        print("4. View Financial Summary")
        print("5. Add Saving Goal")
        print("6. View Saving Goals")
        print("7. Contribute to Saving Goals")
        print("8. Withdraw from Savings Goal")
        print("9. Delete Savings Goal")
        print("10. Search Transactions")
        print("11. Delete Transactions")
        print("12. Set Monthly Budget Limit")
        print("13. View Financial Analytics")
        print("14. Export Transactions to CSV")
        print("15. Clear Data")
        print("16. Exit")
        print("-"*40)

        raw_choice = input("Enter your choice (1-16): ").strip()

        try:
            choice = int(raw_choice)
        except ValueError:
            print("Error: Please enter a valid number for choice.")
            continue
        if choice <1 or choice >16:
            print("Error: Please enter a number between 1 and 16.")
            continue

        if choice == 1:
            cat = input("Enter income category (Salary, Freelance or Gift): ").strip()
            amt = input("Enter amount: ").strip()
            desc = input("Enter description/memo: ").strip()
            tracker.add_transaction("Income", cat, amt, desc)

        elif choice == 2:
            cat = input("Enter expense category (Food, Rent, Utilities, Entertainment):" ).strip()
            amt = input("Enter amount: ").strip()
            desc = input("Enter description: ").strip()
            tracker.add_transaction("Expenses", cat, amt, desc)

        elif choice == 3:
            tracker.list_transactions()

        elif choice == 4:
            tracker.view_summary()

        elif choice == 5:
            name = input("Enter savings goal name (ex. New Car): ").strip()
            target = input("Enter target amount: ").strip()
            tracker.add_goal(name, target)

        elif choice == 6:
            tracker.view_goals()

        elif choice == 7:
            if not tracker.goals:
                print("\nNo goals available.")
            else:
                tracker.view_goals()
                g_idx = input("Enter goal number: ").strip()
                amt = input("Enter amount to contribute: ").strip()
                tracker.contribute_to_goal(g_idx, amt)

        elif choice == 8:
            if not tracker.goals:
                print("\nNo goals available.")
            else:
                tracker.view_goals()
                g_idx = input("Enter goal number to withdraw from: ").strip()
                amt = input("Enter amount to withdraw ($): ").strip()
                tracker.withdraw_from_goal(g_idx, amt)

        elif choice == 9:
            if not tracker.goals:
                print("\nNo goals available.")
            else:
                tracker.view_goals()
                g_idx = input("Enter goal number to withdraw from: ").strip()
                tracker.delete_goal(g_idx)

        elif choice == 10:
            keyword = input("Enter keyword to search: ").strip()
            tracker.search_transaction(keyword)

        elif choice == 11:
            tracker.list_transactions()
            idx_str = input("Enter transaction number to delete: ").strip()
            tracker.delete_transaction(idx_str)

        elif choice == 12:
            limit = input("Enter maximum monthly budget limit ($): ").strip()
            tracker.set_budget_limit(limit)

        elif choice == 13:
            tracker.advanced_analytics()

        elif choice == 14:
            tracker.export_to_csv()

        elif choice == 15:
            tracker.reset_all_data()

        elif choice == 16:
            print("\nExiting... Spend Wisely")
            break


if __name__ == "__main__":
    main()