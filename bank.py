import json
import os
import random
import re
import sys
import msvcrt
from datetime import datetime

DATA_FILE = "bank_data.json"
LOG_FILE = "transactions_log.txt"
IFSC_CODE = "CBKB0000123"

def get_masked_input(prompt=""):
    print(prompt, end='', flush=True)
    password = ""
    while True:
        char = msvcrt.getch()
        if char in {b'\r', b'\n'}:
            print('')
            break
        elif char == b'\x08': # Backspace
            if len(password) > 0:
                password = password[:-1]
                sys.stdout.write('\b \b')
                sys.stdout.flush()
        elif char == b'\x03': # Ctrl+C
            raise KeyboardInterrupt
        else:
            try:
                char_decoded = char.decode('utf-8')
                password += char_decoded
                sys.stdout.write('*')
                sys.stdout.flush()
            except UnicodeDecodeError:
                pass
    return password

class Bank:
    def __init__(self):
        self.data = self.load_data()

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            return {"admin": {"pin": "admin123"}, "accounts": {}}
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {"admin": {"pin": "admin123"}, "accounts": {}}

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.data, f, indent=4)

    def log_transaction(self, acc_no, t_type, amount, balance):
        # File Handling: Append mode
        with open(LOG_FILE, "a") as f:
            date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{date_str}] Acc: {acc_no} | {t_type} | Amount: Rs.{amount:.2f} | Balance: Rs.{balance:.2f}\n")

    def validate_details(self, phone, aadhaar, pan):
        # Phone: 10 digits
        if not re.match(r'^\d{10}$', phone):
            return False
        # Aadhaar: 12 digits
        if not re.match(r'^\d{12}$', aadhaar):
            return False
        # PAN: 5 uppercase letters, 4 digits, 1 uppercase letter
        if not re.match(r'^[A-Z]{5}\d{4}[A-Z]$', pan):
            return False
        return True

    def generate_account_number(self):
        while True:
            acc_no = str(random.randint(100000, 999999))
            if acc_no not in self.data["accounts"]:
                return acc_no

    def create_account(self, name, phone, aadhaar, pan, pin):
        if not self.validate_details(phone, aadhaar, pan):
            return None
            
        acc_no = self.generate_account_number()
        self.data["accounts"][acc_no] = {
            "name": name,
            "phone": phone,
            "aadhaar": aadhaar,
            "pan": pan,
            "pin": pin,
            "balance": 0.0,
            "transactions": []
        }
        self.save_data()
        return acc_no

    def login(self, acc_no, pin):
        account = self.data["accounts"].get(acc_no)
        return account and account["pin"] == pin

    def _process_transaction(self, acc_no, amount, t_type):
        if amount <= 0:
            return False, "Amount must be positive."
            
        if t_type == "withdrawal" and self.data["accounts"][acc_no]["balance"] < amount:
            return False, "Insufficient funds."
            
        if t_type == "deposit":
            self.data["accounts"][acc_no]["balance"] += amount
        else:
            self.data["accounts"][acc_no]["balance"] -= amount
            
        new_balance = self.data["accounts"][acc_no]["balance"]
        
        transaction = {
            "type": t_type,
            "amount": amount,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "balance_after": new_balance
        }
        
        self.data["accounts"][acc_no]["transactions"].append(transaction)
        self.save_data()
        self.log_transaction(acc_no, t_type.capitalize(), amount, new_balance)
        
        return True, f"{t_type.capitalize()} successful."

    def deposit(self, acc_no, amount):
        return self._process_transaction(acc_no, amount, "deposit")

    def withdraw(self, acc_no, amount):
        return self._process_transaction(acc_no, amount, "withdrawal")

    def check_balance(self, acc_no):
        return self.data["accounts"][acc_no]["balance"]

    def transaction_history(self, acc_no):
        return self.data["accounts"][acc_no]["transactions"]

    def admin_login(self, pin):
        return self.data["admin"]["pin"] == pin

    def view_all_accounts(self):
        return self.data["accounts"]


def user_menu(bank, acc_no):
    while True:
        print("\n--- User Menu ---")
        print("1. Deposit Money")
        print("2. Withdraw Money")
        print("3. Check Balance")
        print("4. Transaction History")
        print("5. Logout")
        
        choice = input("Enter your choice (1-5): ")
        
        if choice in ['1', '2']:
            try:
                action = "deposit" if choice == '1' else "withdraw"
                amount = float(input(f"Enter amount to {action}: Rs."))
                success, msg = bank.deposit(acc_no, amount) if choice == '1' else bank.withdraw(acc_no, amount)
                print(msg)
                if success:
                    print("Redirecting to main menu...")
                    break
            except ValueError:
                print("Invalid amount format.")
                
        elif choice == '3':
            balance = bank.check_balance(acc_no)
            print(f"Current Balance: Rs.{balance:.2f}")
            
        elif choice == '4':
            transactions = bank.transaction_history(acc_no)
            if not transactions:
                print("No transactions found.")
            else:
                print("\n--- Transaction History ---")
                print(f"{'Date & Time':<20} | {'Type':<12} | {'Amount':<10} | {'Balance'}")
                print("-" * 65)
                for t in transactions:
                    print(f"{t['date']:<20} | {t['type'].capitalize():<12} | Rs.{t['amount']:<7.2f} | Rs.{t['balance_after']:.2f}")
                    
        elif choice == '5':
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please try again.")

def admin_menu(bank):
    while True:
        print("\n--- Admin Menu ---")
        print("1. View All Accounts")
        print("2. Logout")
        
        choice = input("Enter your choice (1-2): ")
        if choice == '1':
            accounts = bank.view_all_accounts()
            if not accounts:
                print("No accounts exist yet.")
            else:
                print("\n--- All Accounts List ---")
                print(f"{'Acc No':<8} | {'Name':<20} | {'Phone':<12} | {'Balance'}")
                print("-" * 60)
                for acc_no, details in accounts.items():
                    print(f"{acc_no:<8} | {details['name']:<20} | {details['phone']:<12} | Rs.{details['balance']:.2f}")
        elif choice == '2':
            print("Admin logging out...")
            break
        else:
            print("Invalid choice.")


def main():
    bank = Bank()

    while True:
        print("\n" + "="*40)
        print("    Welcome to Chota Bheem Ka Bank    ")
        print("="*40)
        print("1. Create Account")
        print("2. User Login")
        print("3. Admin Login")
        print("4. About Bank")
        print("5. Exit")
        
        choice = input("Enter your choice (1-5): ")

        if choice == '1':
            print("\n--- Create New Account ---")
            name = input("Enter Legal Full Name: ")
            phone = input("Enter Phone Number (10 digits): ")
            aadhaar = input("Enter Aadhaar Number (12 digits): ")
            pan = input("Enter PAN Number (e.g. ABCDE1234F): ").upper()
            pin = get_masked_input("Create Netbanking PIN: ")
            
            if not all([name, phone, aadhaar, pan, pin]):
                print("Error: All fields are required!")
                continue
                
            acc_no = bank.create_account(name, phone, aadhaar, pan, pin)
            if not acc_no:
                print("\nInvalid details provided. Please check Phone, Aadhaar, and PAN format.")
            else:
                print(f"\nAccount created successfully!")
                print(f"Your Account Number is: {acc_no}")
                print(f"Your IFSC Code is: {IFSC_CODE}")
                print(f"Please remember your Account Number and PIN for login.")

        elif choice == '2':
            print("\n--- User Login ---")
            acc_no = input("Enter Account Number: ")
            pin = get_masked_input("Enter Netbanking PIN: ")
            
            if bank.login(acc_no, pin):
                print(f"\nLogin Successful! Welcome, {bank.data['accounts'][acc_no]['name']}.")
                user_menu(bank, acc_no)
            else:
                print("\nInvalid Account Number or PIN.")

        elif choice == '3':
            print("\n--- Admin Login ---")
            pin = get_masked_input("Enter Admin PIN: ")
            if bank.admin_login(pin):
                print("\nAdmin Login Successful!")
                admin_menu(bank)
            else:
                print("\nInvalid Admin PIN.")

        elif choice == '4':
            print("\n--- About Bank ---")
            print("Welcome to Chota Bheem Ka Bank!")
            print("Established with the vision of providing simple, secure, and purely Pythonic banking solutions.")
            print(f"Bank IFSC Code: {IFSC_CODE}")
            print("Protecting your Dholakpur assets since 2026.")

        elif choice == '5':
            print("\nThank you for banking with Chota Bheem Ka Bank. Goodbye!")
            break
            
        else:
            print("Invalid choice. Please enter a number between 1 and 5.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting application. Goodbye!")
