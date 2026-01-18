import tkinter as tk
from tkinter import ttk, messagebox
from database import db
from ui.dashboard_window import DashboardWindow

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Gym Management System - Login")
        self.root.geometry("400x350")
        
        # Make window not resizable
        self.root.resizable(False, False)
        
        # Center window
        self.center_window()
        
        # Initialize database
        db.initialize_database()
        
        self.create_widgets()
    
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="40")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(main_frame, text="🏋️ Gym Management System", 
                 font=('Helvetica', 20, 'bold')).pack(pady=(0, 30))
        
        # Username
        ttk.Label(main_frame, text="Username:").pack(anchor=tk.W, pady=(0, 5))
        self.username_var = tk.StringVar()
        username_entry = ttk.Entry(main_frame, textvariable=self.username_var, width=30)
        username_entry.pack(pady=(0, 15))
        
        # Password
        ttk.Label(main_frame, text="Password:").pack(anchor=tk.W, pady=(0, 5))
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(main_frame, textvariable=self.password_var, show="*", width=30)
        password_entry.pack(pady=(0, 20))
        
        # Login button
        login_btn = ttk.Button(main_frame, text="Login", command=self.login, width=20)
        login_btn.pack()
        
        # Default credentials label
        ttk.Label(main_frame, text="Default: admin / admin123", 
                 font=('Helvetica', 9), foreground="gray").pack(pady=(20, 0))
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda e: self.login())
        
        # Focus on username field
        username_entry.focus_set()
    
    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
        
        # Check credentials
        query = "SELECT id, username, role FROM users WHERE username = %s AND password = %s"
        result = db.execute_query(query, (username, password), fetch=True)
        
        if result:
            user = result[0]
            self.open_dashboard(user['id'])
        else:
            messagebox.showerror("Error", "Invalid username or password")
    
    def open_dashboard(self, user_id):
        self.root.destroy()
        root = tk.Tk()
        app = DashboardWindow(root, user_id)
        root.mainloop()

def main():
    # Create main window
    root = tk.Tk()
    
    # Set application icon (optional)
    # root.iconbitmap('icon.ico')  # Uncomment if you have an icon
    
    # Create login window
    login_app = LoginWindow(root)
    
    # Start main loop
    root.mainloop()

if __name__ == "__main__":
    print("🚀 Starting Gym Management System...")
    main()