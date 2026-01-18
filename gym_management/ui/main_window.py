import tkinter as tk
from tkinter import ttk, messagebox
import ttkbootstrap as tb
from datetime import datetime
from models import Member, Subscription, CheckIn, Report

class MainWindow:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id
        self.root.title("Gym Management System")
        self.root.geometry("1200x700")
        
        # Apply ttkbootstrap theme
        self.style = tb.Style("darkly")
        
        self.setup_ui()
        self.load_dashboard()
    
    def setup_ui(self):
        # Create menu bar
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Manage menu
        manage_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Manage", menu=manage_menu)
        manage_menu.add_command(label="Members", command=self.open_members)
        manage_menu.add_command(label="Subscriptions", command=self.open_subscriptions)
        manage_menu.add_command(label="Check-ins", command=self.open_checkins)
        
        # Reports menu
        reports_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Reports", menu=reports_menu)
        reports_menu.add_command(label="Member Report", command=self.open_reports)
        reports_menu.add_command(label="Revenue Report", command=self.open_revenue_report)
        
        # Create main frame
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(1, weight=1)
        
        # Header
        header_frame = ttk.Frame(self.main_frame)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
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
        dashboard_frame = ttk.LabelFrame(self.main_frame, text="Dashboard", padding="10")
        dashboard_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        dashboard_frame.columnconfigure(0, weight=1)
        dashboard_frame.columnconfigure(1, weight=1)
        dashboard_frame.columnconfigure(2, weight=1)
        dashboard_frame.columnconfigure(3, weight=1)
        
        # Stats cards
        self.total_members_card = self.create_stat_card(dashboard_frame, "Total Members", "0", 0, 0)
        self.active_subs_card = self.create_stat_card(dashboard_frame, "Active Subscriptions", "0", 0, 1)
        self.today_checkins_card = self.create_stat_card(dashboard_frame, "Today's Check-ins", "0", 0, 2)
        self.expiring_subs_card = self.create_stat_card(dashboard_frame, "Expiring Soon", "0", 0, 3)
    
    def create_stat_card(self, parent, title, value, row, col):
        card = ttk.Frame(parent, relief=tk.RIDGE, borderwidth=2)
        card.grid(row=row, column=col, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        card.columnconfigure(0, weight=1)
        
        ttk.Label(card, text=title, font=('Helvetica', 10)).grid(row=0, column=0, pady=(5, 2))
        value_label = ttk.Label(card, text=value, font=('Helvetica', 24, 'bold'))
        value_label.grid(row=1, column=0, pady=(0, 5))
        
        return value_label
    
    def create_quick_actions(self):
        actions_frame = ttk.LabelFrame(self.main_frame, text="Quick Actions", padding="10")
        actions_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=5, pady=5, columnspan=2)
        
        ttk.Button(actions_frame, text="➕ New Member", 
                  command=self.open_new_member, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(actions_frame, text="📝 New Subscription", 
                  command=self.open_new_subscription, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(actions_frame, text="✅ Quick Check-in", 
                  command=self.quick_checkin, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(actions_frame, text="📊 Generate Report", 
                  command=self.open_reports, width=15).pack(side=tk.LEFT, padx=5)
    
    def create_recent_checkins(self):
        checkins_frame = ttk.LabelFrame(self.main_frame, text="Recent Check-ins", padding="10")
        checkins_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        checkins_frame.columnconfigure(0, weight=1)
        checkins_frame.rowconfigure(0, weight=1)
        
        # Create treeview
        columns = ('Time', 'Member', 'Code', 'Type', 'Sessions')
        self.checkins_tree = ttk.Treeview(checkins_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            self.checkins_tree.heading(col, text=col)
            self.checkins_tree.column(col, width=100)
        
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
        
        # Load recent checkins
        self.load_recent_checkins()
    
    def load_recent_checkins(self):
        # Clear existing items
        for item in self.checkins_tree.get_children():
            self.checkins_tree.delete(item)
        
        checkins = CheckIn.get_today_checkins()
        for checkin in checkins:
            self.checkins_tree.insert('', tk.END, values=(
                checkin['checkin_time'].strftime('%H:%M'),
                checkin['member_name'],
                checkin['member_code'],
                checkin['checkin_type'].capitalize(),
                f"{checkin['remaining_sessions']}/{checkin['total_sessions']}"
            ))
    
    def update_time(self):
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
    
    def open_members(self):
        from ui.members_window import SimpleMembersWindow
    # Create a new window for members management
        members_window = tk.Toplevel(self.root)
        SimpleMembersWindow(members_window, self.user_id)
        members_window.title("Member Management")
        members_window.geometry("800x600")
    
    # Center the window
        members_window.update_idletasks()
        width = members_window.winfo_width()
        height = members_window.winfo_height()
        x = (members_window.winfo_screenwidth() // 2) - (width // 2)
        y = (members_window.winfo_screenheight() // 2) - (height // 2)
        members_window.geometry(f'{width}x{height}+{x}+{y}')
    
    def open_subscriptions(self):
        from ui.subscriptions_window import SubscriptionsWindow
        self.open_new_window(SubscriptionsWindow, "Manage Subscriptions")
    
    def open_checkins(self):
        from ui.checkins_window import CheckinsWindow
        self.open_new_window(CheckinsWindow, "Manage Check-ins")
    
    def open_reports(self):
        from ui.reports_window import ReportsWindow
        self.open_new_window(ReportsWindow, "Reports")
    
    def open_new_window(self, window_class, title):
        new_window = tk.Toplevel(self.root)
        window_class(new_window, self.user_id)
        new_window.title(title)
        new_window.geometry("1000x600")
    
def open_new_member(self):
    try:
        from ui.members_window import MemberForm
        # Get the main window reference
        parent = self.root
        
        # Create the form
        form = tk.Toplevel(parent)
        # Pass None as member since it's a new member
        MemberForm(form, self.user_id, self, None)
        form.title("New Member")
        form.geometry("600x700")
        
        # Make form modal
        form.transient(parent)
        form.grab_set()
        
        # Center the form
        form.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (form.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (form.winfo_height() // 2)
        form.geometry(f"+{x}+{y}")
        
    except Exception as e:
        print(f"Error opening form: {e}")
        import traceback
        traceback.print_exc()
    
    def open_new_subscription(self):
        # Simplified version
        messagebox.showinfo("Info", "New subscription form would open here")
    
    def quick_checkin(self):
        # Simplified version
        from ui.checkins_window import CheckinsWindow
        window = tk.Toplevel(self.root)
        CheckinsWindow(window, self.user_id)
        window.title("Quick Check-in")
        window.geometry("400x300")
    
    def open_revenue_report(self):
        # Simplified version
        messagebox.showinfo("Info", "Revenue report would open here")