import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from models import Member, Subscription, CheckIn, Report

class DashboardWindow:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id
        self.root.title("Gym Management System - Dashboard")
        self.root.geometry("1000x700")
        
        self.setup_ui()
        self.load_dashboard()
    
    def setup_ui(self):
        # Create main frame
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(1, weight=1)
        
        # Header
        header_frame = ttk.Frame(self.main_frame)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # Title
        ttk.Label(header_frame, text="🏋️ Gym Management System", 
                 font=('Helvetica', 24, 'bold')).pack(side=tk.LEFT)
        
        # Current time label
        self.time_label = ttk.Label(header_frame, text="", font=('Helvetica', 10))
        self.time_label.pack(side=tk.RIGHT)
        self.update_time()
        
        # Dashboard frames
        self.create_dashboard()
        
        # Quick actions frame
        self.create_quick_actions()
        
        # Recent checkins frame
        self.create_recent_checkins()
    
    def create_dashboard(self):
        dashboard_frame = ttk.LabelFrame(self.main_frame, text="Dashboard Overview", padding="20")
        dashboard_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Create 2x2 grid for stats
        for i in range(2):
            dashboard_frame.columnconfigure(i, weight=1)
            dashboard_frame.rowconfigure(i, weight=1)
        
        # Stats cards
        self.total_members_card = self.create_stat_card(dashboard_frame, "Total Members", "0", 0, 0)
        self.active_subs_card = self.create_stat_card(dashboard_frame, "Active Subscriptions", "0", 0, 1)
        self.today_checkins_card = self.create_stat_card(dashboard_frame, "Today's Check-ins", "0", 1, 0)
        self.expiring_subs_card = self.create_stat_card(dashboard_frame, "Expiring Soon", "0", 1, 1)
    
    def create_stat_card(self, parent, title, value, row, col):
        card = ttk.Frame(parent, relief=tk.RIDGE, borderwidth=2, padding="20")
        card.grid(row=row, column=col, padx=10, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
        card.columnconfigure(0, weight=1)
        
        # Title
        ttk.Label(card, text=title, font=('Helvetica', 12)).grid(row=0, column=0, pady=(0, 10))
        
        # Value
        value_label = ttk.Label(card, text=value, font=('Helvetica', 28, 'bold'))
        value_label.grid(row=1, column=0, pady=(0, 10))
        
        # Icon based on title
        icon = "👥" if "Members" in title else "📋" if "Subscriptions" in title else "✅" if "Check-ins" in title else "⏰"
        ttk.Label(card, text=icon, font=('Helvetica', 20)).grid(row=2, column=0)
        
        return value_label
    
    def create_quick_actions(self):
        actions_frame = ttk.LabelFrame(self.main_frame, text="Quick Actions", padding="15")
        actions_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=5, pady=10, columnspan=2)
        
        # Create a frame for buttons
        buttons_frame = ttk.Frame(actions_frame)
        buttons_frame.pack()
        
        # Action buttons
        actions = [
            ("➕ New Member", self.open_members_window),
            ("📝 New Subscription", self.open_subscriptions),
            ("✅ Quick Check-in", self.quick_checkin),
            ("📊 Generate Report", self.open_reports)
        ]
        
        for text, command in actions:
            btn = ttk.Button(buttons_frame, text=text, command=command, width=18)
            btn.pack(side=tk.LEFT, padx=5)
    
    def create_recent_checkins(self):
        checkins_frame = ttk.LabelFrame(self.main_frame, text="Recent Check-ins", padding="15")
        checkins_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        checkins_frame.columnconfigure(0, weight=1)
        checkins_frame.rowconfigure(0, weight=1)
        
        # Create treeview
        columns = ('Time', 'Member', 'Code', 'Type', 'Remaining')
        self.checkins_tree = ttk.Treeview(checkins_frame, columns=columns, show='headings', height=8)
        
        # Configure columns
        col_widths = {'Time': 120, 'Member': 150, 'Code': 80, 'Type': 80, 'Remaining': 100}
        for col in columns:
            self.checkins_tree.heading(col, text=col)
            self.checkins_tree.column(col, width=col_widths.get(col, 100))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(checkins_frame, orient=tk.VERTICAL, command=self.checkins_tree.yview)
        self.checkins_tree.configure(yscrollcommand=scrollbar.set)
        
        self.checkins_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
    
    def load_dashboard(self):
        # Load stats
        total_members = Report.get_member_count()
        active_subs = Report.get_active_subscriptions_count()
        today_checkins = Report.get_today_checkins_count()
        
        self.total_members_card.config(text=str(total_members))
        self.active_subs_card.config(text=str(active_subs))
        self.today_checkins_card.config(text=str(today_checkins))
        self.expiring_subs_card.config(text="0")  # Placeholder
        
        # Load recent checkins
        self.load_recent_checkins()
    
    def load_recent_checkins(self):
        # Clear existing items
        for item in self.checkins_tree.get_children():
            self.checkins_tree.delete(item)
        
        checkins = CheckIn.get_today_checkins()
        for checkin in checkins:
            self.checkins_tree.insert('', tk.END, values=(
                checkin['checkin_time'].strftime('%H:%M:%S'),
                checkin['member_name'],
                checkin['member_code'],
                checkin['checkin_type'].upper(),
                f"{checkin['remaining_sessions']}/{checkin['total_sessions']}" if checkin['total_sessions'] else "Unlimited"
            ))
    
    def update_time(self):
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
    
    def open_members_window(self):
        from ui.members_window import MembersWindow
        self.open_new_window(MembersWindow, "Member Management")
    
    def open_subscriptions(self):
        messagebox.showinfo("Info", "Subscription management will be implemented soon!")
    
    def quick_checkin(self):
        messagebox.showinfo("Info", "Quick check-in will be implemented soon!")
    
    def open_reports(self):
        messagebox.showinfo("Info", "Reports will be implemented soon!")
    
    def open_new_window(self, window_class, title):
        new_window = tk.Toplevel(self.root)
        window_class(new_window, self.user_id)
        new_window.title(title)
        new_window.geometry("900x600")
        
        # Center window
        new_window.update_idletasks()
        width = new_window.winfo_width()
        height = new_window.winfo_height()
        x = (new_window.winfo_screenwidth() // 2) - (width // 2)
        y = (new_window.winfo_screenheight() // 2) - (height // 2)
        new_window.geometry(f'{width}x{height}+{x}+{y}')