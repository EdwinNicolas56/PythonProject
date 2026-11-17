import unittest
from COP_Project import BudgetTracker, SavingGoal

class TestBudgetTracker(unittest.TestCase):
    def setUp(self):
        self.test_filename = "test_budget_data.json"
        self.tracker = BudgetTracker(self.test_filename)
        self.tracker.transactions = []
        self.tracker.goals = []

    def test_add_income(self):
        """Test adding a valid income transaction."""
        self.tracker.add_transaction(t_type="Income", category="Salary", amount="2500.00",
                                     description="Monthly paycheck")
        self.assertEqual(len(self.tracker.transactions), 1)
        self.assertEqual(self.tracker.transactions[0].t_type, "Income")
        self.assertEqual(self.tracker.transactions[0].amount, 2500.0)
        self.assertEqual(self.tracker.transactions[0].description, "Monthly paycheck")  # Fixed description check

    def test_add_expense(self):
        """Test adding a valid expense transaction."""
        self.tracker.add_transaction(t_type="Expense", category="Food", amount="54.25", description="Groceries")
        self.assertEqual(len(self.tracker.transactions), 1)
        self.assertEqual(self.tracker.transactions[0].t_type, "Expense")
        self.assertEqual(self.tracker.transactions[0].amount, 54.25)

    def test_add_saving(self):
        """Test creating a new savings goal."""
        self.tracker.add_goal(name="New Laptop", target_amount="1200.00")
        self.assertEqual(len(self.tracker.goals), 1)
        # Fixed: SavingsGoal uses .name instead of .t_type
        self.assertEqual(self.tracker.goals[0].name, "New Laptop")
        self.assertEqual(self.tracker.goals[0].target_amount, 1200.0)

    def test_goal_deposit_and_progress(self):
        """Test depositing money into a savings goal and checking math calculations."""
        goal = SavingGoal("Emergency Fund", 500.0)
        goal.deposit(125.0)
        self.assertEqual(goal.current_saved, 125.0)
        self.assertEqual(goal.get_progress_percentage(), 25.0)

    def test_delete_transaction(self):
        """Test deleting a transaction by index."""
        self.tracker.add_transaction(t_type="Expense", category="Entertainment", amount="60.00", description="Concert tickets")
        self.assertEqual(len(self.tracker.transactions), 1)
        self.tracker.delete_transaction("1")
        self.assertEqual(len(self.tracker.transactions), 0)

    def test_set_budget_limit(self):
        """Test setting a valid monthly budget limit."""
        self.tracker.set_budget_limit("1500.00")
        self.assertEqual(self.tracker.monthly_budget_limit, 1500.0)

    def test_goal_withdrawal(self):
        """Test withdrawing money from a savings goal."""
        goal = SavingGoal("Vacation", 1000.0, current_saved=400.0)
        success = goal.withdraw("150.00")
        self.assertTrue(success)
        self.assertEqual(goal.current_saved, 250.0)


if __name__ == "__main__":
    unittest.main()