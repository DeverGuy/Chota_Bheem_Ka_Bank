import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
from bank import Bank, IFSC_CODE

class BankGUI:
    def __init__(self, root):
        self.bank = Bank()
        self.root = root
        self.root.title("Chota Bheem Ka Bank")
        self.root.geometry("500x450")
        self.root.configure(bg="#f0f0f0")
        
        self.main_menu()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def main_menu(self):
        self.clear_window()
        
        tk.Label(self.root, text="Welcome to Chota Bheem Ka Bank", font=("Helvetica", 16, "bold"), bg="#f0f0f0").pack(pady=20)
        
        tk.Button(self.root, text="Create Account", width=20, font=("Helvetica", 12), command=self.create_account_screen).pack(pady=10)
        tk.Button(self.root, text="User Login", width=20, font=("Helvetica", 12), command=self.user_login_screen).pack(pady=10)
        tk.Button(self.root, text="Admin Login", width=20, font=("Helvetica", 12), command=self.admin_login_screen).pack(pady=10)
        tk.Button(self.root, text="About Bank", width=20, font=("Helvetica", 12), command=self.about_screen).pack(pady=10)
        tk.Button(self.root, text="Exit", width=20, font=("Helvetica", 12), command=self.root.quit).pack(pady=10)

    def create_account_screen(self):
        self.clear_window()
        tk.Label(self.root, text="Create New Account", font=("Helvetica", 16, "bold"), bg="#f0f0f0").pack(pady=10)
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack()
        
        tk.Label(frame, text="Legal Full Name:", bg="#f0f0f0").grid(row=0, column=0, pady=5, sticky="e")
        name_entry = tk.Entry(frame, width=30)
        name_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(frame, text="Phone Number (10 digits):", bg="#f0f0f0").grid(row=1, column=0, pady=5, sticky="e")
        phone_entry = tk.Entry(frame, width=30)
        phone_entry.grid(row=1, column=1, pady=5)
        
        tk.Label(frame, text="Aadhaar Number (12 digits):", bg="#f0f0f0").grid(row=2, column=0, pady=5, sticky="e")
        aadhaar_entry = tk.Entry(frame, width=30)
        aadhaar_entry.grid(row=2, column=1, pady=5)
        
        tk.Label(frame, text="PAN Number:", bg="#f0f0f0").grid(row=3, column=0, pady=5, sticky="e")
        pan_entry = tk.Entry(frame, width=30)
        pan_entry.grid(row=3, column=1, pady=5)
        
        tk.Label(frame, text="Netbanking PIN:", bg="#f0f0f0").grid(row=4, column=0, pady=5, sticky="e")
        pin_entry = tk.Entry(frame, width=30, show="*")
        pin_entry.grid(row=4, column=1, pady=5)

        def submit():
            name = name_entry.get().strip()
            phone = phone_entry.get().strip()
            aadhaar = aadhaar_entry.get().strip()
            pan = pan_entry.get().strip().upper()
            pin = pin_entry.get().strip()
            
            if not all([name, phone, aadhaar, pan, pin]):
                messagebox.showerror("Error", "All fields are required!")
                return
                
            acc_no = self.bank.create_account(name, phone, aadhaar, pan, pin)
            if not acc_no:
                messagebox.showerror("Error", "Invalid details provided. Please check Phone, Aadhaar, and PAN format.")
            else:
                messagebox.showinfo("Success", f"Account created successfully!\n\nYour Account No is: {acc_no}\nYour IFSC Code is: {IFSC_CODE}\n\nPlease remember your Account No and PIN for login.")
                self.main_menu()

        tk.Button(self.root, text="Create", font=("Helvetica", 10, "bold"), width=15, command=submit).pack(pady=15)
        tk.Button(self.root, text="Back", width=15, command=self.main_menu).pack()

    def user_login_screen(self):
        self.clear_window()
        tk.Label(self.root, text="User Login", font=("Helvetica", 16, "bold"), bg="#f0f0f0").pack(pady=20)
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack()
        
        tk.Label(frame, text="Account Number:", bg="#f0f0f0").grid(row=0, column=0, pady=5, sticky="e")
        acc_entry = tk.Entry(frame, width=25)
        acc_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(frame, text="Netbanking PIN:", bg="#f0f0f0").grid(row=1, column=0, pady=5, sticky="e")
        pin_entry = tk.Entry(frame, width=25, show="*")
        pin_entry.grid(row=1, column=1, pady=5)
        
        def login():
            acc_no = acc_entry.get().strip()
            pin = pin_entry.get().strip()
            if self.bank.login(acc_no, pin):
                self.user_dashboard(acc_no)
            else:
                messagebox.showerror("Error", "Invalid Account Number or PIN.")
                
        tk.Button(self.root, text="Login", font=("Helvetica", 10, "bold"), width=15, command=login).pack(pady=15)
        tk.Button(self.root, text="Back", width=15, command=self.main_menu).pack()

    def user_dashboard(self, acc_no):
        self.clear_window()
        name = self.bank.data["accounts"][acc_no]["name"]
        tk.Label(self.root, text=f"Welcome, {name}", font=("Helvetica", 16, "bold"), bg="#f0f0f0").pack(pady=15)
        
        def show_balance():
            balance = self.bank.check_balance(acc_no)
            messagebox.showinfo("Balance", f"Current Balance: Rs.{balance:.2f}")

        def handle_deposit():
            amount = simpledialog.askfloat("Deposit", "Enter amount to deposit (Rs):")
            if amount is not None:
                success, msg = self.bank.deposit(acc_no, amount)
                if success:
                    messagebox.showinfo("Success", msg)
                    self.main_menu() # Redirects user to login/main menu again
                else:
                    messagebox.showerror("Error", msg)

        def handle_withdraw():
            amount = simpledialog.askfloat("Withdraw", "Enter amount to withdraw (Rs):")
            if amount is not None:
                success, msg = self.bank.withdraw(acc_no, amount)
                if success:
                    messagebox.showinfo("Success", msg)
                    self.main_menu() # Redirects user to login/main menu again
                else:
                    messagebox.showerror("Error", msg)
                    
        def show_transactions():
            transactions = self.bank.transaction_history(acc_no)
            top = tk.Toplevel(self.root)
            top.title("Transaction History")
            top.geometry("550x300")
            
            txt = scrolledtext.ScrolledText(top, width=65, height=15)
            txt.pack(padx=10, pady=10)
            
            if not transactions:
                txt.insert(tk.END, "No transactions found.")
            else:
                txt.insert(tk.END, f"{'Date':<20} | {'Type':<12} | {'Amount':<10} | {'Balance'}\n")
                txt.insert(tk.END, "-"*65 + "\n")
                for t in transactions:
                    txt.insert(tk.END, f"{t['date']:<20} | {t['type'].capitalize():<12} | Rs.{t['amount']:<7.2f} | Rs.{t['balance_after']:.2f}\n")
            txt.config(state=tk.DISABLED)

        tk.Button(self.root, text="Check Balance", width=20, font=("Helvetica", 11), command=show_balance).pack(pady=5)
        tk.Button(self.root, text="Deposit Money", width=20, font=("Helvetica", 11), command=handle_deposit).pack(pady=5)
        tk.Button(self.root, text="Withdraw Money", width=20, font=("Helvetica", 11), command=handle_withdraw).pack(pady=5)
        tk.Button(self.root, text="Transaction History", width=20, font=("Helvetica", 11), command=show_transactions).pack(pady=5)
        tk.Button(self.root, text="Logout", width=20, font=("Helvetica", 11), command=self.main_menu).pack(pady=15)

    def admin_login_screen(self):
        self.clear_window()
        tk.Label(self.root, text="Admin Login", font=("Helvetica", 16, "bold"), bg="#f0f0f0").pack(pady=20)
        
        tk.Label(self.root, text="Admin PIN:", bg="#f0f0f0").pack()
        pin_entry = tk.Entry(self.root, show="*", width=25)
        pin_entry.pack(pady=5)
        
        def login():
            pin = pin_entry.get().strip()
            if self.bank.admin_login(pin):
                self.admin_dashboard()
            else:
                messagebox.showerror("Error", "Invalid Admin PIN.")
                
        tk.Button(self.root, text="Login", font=("Helvetica", 10, "bold"), width=15, command=login).pack(pady=15)
        tk.Button(self.root, text="Back", width=15, command=self.main_menu).pack()

    def admin_dashboard(self):
        self.clear_window()
        tk.Label(self.root, text="Admin Dashboard - All Accounts", font=("Helvetica", 16, "bold"), bg="#f0f0f0").pack(pady=10)
        
        txt = scrolledtext.ScrolledText(self.root, width=60, height=15)
        txt.pack(padx=10, pady=10)
        
        accounts = self.bank.view_all_accounts()
        if not accounts:
            txt.insert(tk.END, "No accounts exist yet.")
        else:
            txt.insert(tk.END, f"{'Acc No':<8} | {'Name':<20} | {'Phone':<12} | {'Balance'}\n")
            txt.insert(tk.END, "-"*60 + "\n")
            for acc_no, details in accounts.items():
                txt.insert(tk.END, f"{acc_no:<8} | {details['name']:<20} | {details['phone']:<12} | Rs.{details['balance']:.2f}\n")
        txt.config(state=tk.DISABLED)
        
        tk.Button(self.root, text="Logout", width=15, command=self.main_menu).pack(pady=10)

    def about_screen(self):
        messagebox.showinfo("About Bank", f"Chota Bheem Ka Bank\n\nPure Pythonic Banking Solutions.\nBank IFSC Code: {IFSC_CODE}\n\nProtecting Dholakpur since 2026.")

if __name__ == "__main__":
    root = tk.Tk()
    app = BankGUI(root)
    root.mainloop()
