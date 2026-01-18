import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
from models import Member
import os
from database import db

class MembersWindow:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id
        
        # Set window properties
        self.root.title("Member Management")
        self.root.geometry("1000x700")
        
        self.setup_ui()
        self.load_members()
    
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(main_frame, text="📋 Member Management", 
                 font=('Helvetica', 18, 'bold')).pack(pady=(0, 20))
        
        # Search frame
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # Bind search event
        search_entry.bind('<KeyRelease>', self.on_search)
        
        # Buttons
        ttk.Button(search_frame, text="➕ Add New Member", 
                  command=self.open_new_member_form, width=20).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(search_frame, text="🔄 Refresh", 
                  command=self.load_members, width=15).pack(side=tk.RIGHT, padx=5)
        
        # Members treeview with scrollbars
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create treeview
        columns = ('ID', 'Code', 'Name', 'Phone', 'Email', 'Gender', 'DOB', 'Joined')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        # Configure headings
        col_widths = {
            'ID': 50, 'Code': 100, 'Name': 150, 'Phone': 120,
            'Email': 150, 'Gender': 80, 'DOB': 100, 'Joined': 120
        }
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths.get(col, 100))
        
        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Configure grid weights
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Action buttons frame
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(action_frame, text="👁️ View Details", 
                  command=self.view_member_details, width=15).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(action_frame, text="✏️ Edit", 
                  command=self.edit_member, width=15).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(action_frame, text="🗑️ Delete", 
                  command=self.delete_member, width=15).pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="", foreground="green")
        self.status_label.pack(pady=(10, 0))
        
        # Bind double click
        self.tree.bind('<Double-1>', lambda e: self.view_member_details())
    
    def load_members(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        members = Member.get_all()
        for member in members:
            # Format dates
            dob = member['date_of_birth'].strftime('%Y-%m-%d') if member['date_of_birth'] else ''
            joined = member['created_at'].strftime('%Y-%m-%d') if member['created_at'] else ''
            
            self.tree.insert('', tk.END, values=(
                member['id'],
                member['member_code'],
                member['name'],
                member['phone'] or '',
                member['email'] or '',
                member['gender'] or '',
                dob,
                joined
            ))
        
        # Update status
        self.status_label.config(text=f"Total Members: {len(members)}")
    
    def on_search(self, event=None):
        search_term = self.search_var.get().strip()
        if not search_term:
            self.load_members()
            return
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        members = Member.search(search_term)
        for member in members:
            dob = member['date_of_birth'].strftime('%Y-%m-%d') if member['date_of_birth'] else ''
            joined = member['created_at'].strftime('%Y-%m-%d') if member['created_at'] else ''
            
            self.tree.insert('', tk.END, values=(
                member['id'],
                member['member_code'],
                member['name'],
                member['phone'] or '',
                member['email'] or '',
                member['gender'] or '',
                dob,
                joined
            ))
        
        self.status_label.config(text=f"Found {len(members)} members")
    
    def open_new_member_form(self):
        NewMemberForm(self.root, self.user_id, self)
    
    def get_selected_member(self):
        selection = self.tree.selection()
        if not selection:
            return None
        
        item = self.tree.item(selection[0])
        member_id = item['values'][0]
        return Member.get_by_id(member_id)
    
    def view_member_details(self):
        member = self.get_selected_member()
        if not member:
            messagebox.showwarning("Warning", "Please select a member first!")
            return
        
        # Create details window
        details_window = tk.Toplevel(self.root)
        details_window.title(f"Member Details - {member.name}")
        details_window.geometry("500x500")
        
        # Center window
        details_window.update_idletasks()
        width = details_window.winfo_width()
        height = details_window.winfo_height()
        x = (details_window.winfo_screenwidth() // 2) - (width // 2)
        y = (details_window.winfo_screenheight() // 2) - (height // 2)
        details_window.geometry(f'{width}x{height}+{x}+{y}')
        
        # Create form to display details
        form_frame = ttk.Frame(details_window, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(form_frame, text=f"👤 {member.name}", 
                 font=('Helvetica', 16, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        row = 1
        details = [
            ("Member Code:", member.member_code),
            ("Name:", member.name),
            ("Email:", member.email or "Not provided"),
            ("Phone:", member.phone or "Not provided"),
            ("Gender:", member.gender or "Not specified"),
            ("Date of Birth:", str(member.date_of_birth) if member.date_of_birth else "Not provided"),
            ("Marital Status:", member.marital_status or "Not specified"),
            ("Occupation:", member.occupation or "Not provided"),
            ("Job Title:", member.job_title or "Not provided"),
            ("Joined On:", member.created_at.strftime('%Y-%m-%d %H:%M:%S') if member.created_at else "N/A")
        ]
        
        for label, value in details:
            ttk.Label(form_frame, text=label, font=('Helvetica', 10, 'bold')).grid(
                row=row, column=0, sticky=tk.W, pady=5)
            ttk.Label(form_frame, text=value).grid(
                row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            row += 1
        
        # Close button
        ttk.Button(form_frame, text="Close", 
                  command=details_window.destroy).grid(row=row, column=0, columnspan=2, pady=20)
    
    def edit_member(self):
        member = self.get_selected_member()
        if member:
            NewMemberForm(self.root, self.user_id, self, member)
        else:
            messagebox.showwarning("Warning", "Please select a member to edit!")
    
    def delete_member(self):
        member = self.get_selected_member()
        if not member:
            messagebox.showwarning("Warning", "Please select a member to delete!")
            return
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", 
                                  f"Are you sure you want to delete member:\n\n"
                                  f"Name: {member.name}\n"
                                  f"Code: {member.member_code}\n\n"
                                  f"This action cannot be undone!"):
            return
        
        try:
            # Check if member has subscriptions
            check_query = "SELECT COUNT(*) as count FROM subscriptions WHERE member_id = %s"
            result = db.execute_query(check_query, (member.id,), fetch=True)
            
            if result and result[0]['count'] > 0:
                messagebox.showwarning("Cannot Delete", 
                    f"Cannot delete {member.name} because they have active subscriptions.\n"
                    f"Please cancel all subscriptions first.")
                return
            
            # Delete member
            delete_query = "DELETE FROM members WHERE id = %s"
            db.execute_query(delete_query, (member.id,))
            
            messagebox.showinfo("Success", f"Member '{member.name}' deleted successfully!")
            self.load_members()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete member: {str(e)}")

class NewMemberForm:
    def __init__(self, parent, user_id, callback_window, member=None):
        self.window = tk.Toplevel(parent)
        self.user_id = user_id
        self.callback_window = callback_window
        self.member = member
        
        self.window.title("➕ New Member" if not member else f"✏️ Edit Member: {member.name}")
        self.window.geometry("550x700")
        
        # Make window not resizable
        self.window.resizable(False, False)
        
        # Center window
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
        
        self.create_form()
        if member:
            self.load_member_data()
    
    def create_form(self):
        # Main frame
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = "New Member Registration" if not self.member else "Edit Member Details"
        ttk.Label(main_frame, text=title, 
                 font=('Helvetica', 16, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Required fields section
        ttk.Label(main_frame, text="Required Information", 
                 font=('Helvetica', 11, 'bold'), foreground="blue").grid(
                     row=1, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        row = 2
        
        # Member Code (required)
        ttk.Label(main_frame, text="Member Code *:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.code_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.code_var, width=30).grid(
            row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Name (required)
        ttk.Label(main_frame, text="Full Name *:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.name_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.name_var, width=30).grid(
            row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Optional fields section
        ttk.Label(main_frame, text="Additional Information", 
                 font=('Helvetica', 11, 'bold'), foreground="blue").grid(
                     row=row, column=0, columnspan=2, sticky=tk.W, pady=(20, 10))
        row += 1
        
        # Phone
        ttk.Label(main_frame, text="Phone Number:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.phone_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.phone_var, width=30).grid(
            row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Email
        ttk.Label(main_frame, text="Email Address:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.email_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.email_var, width=30).grid(
            row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Gender
        ttk.Label(main_frame, text="Gender:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.gender_var = tk.StringVar(value="")
        gender_combo = ttk.Combobox(main_frame, textvariable=self.gender_var, 
                                   values=['', 'male', 'female'], width=28, state='readonly')
        gender_combo.grid(row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Date of Birth
        ttk.Label(main_frame, text="Date of Birth:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.dob_entry = DateEntry(main_frame, width=28, background='darkblue',
                                  foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.dob_entry.grid(row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Marital Status
        ttk.Label(main_frame, text="Marital Status:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.marital_var = tk.StringVar(value="")
        marital_combo = ttk.Combobox(main_frame, textvariable=self.marital_var,
                                    values=['', 'single', 'married'], width=28, state='readonly')
        marital_combo.grid(row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Occupation
        ttk.Label(main_frame, text="Occupation:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.occupation_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.occupation_var, width=30).grid(
            row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Job Title
        ttk.Label(main_frame, text="Job Title:").grid(row=row, column=0, sticky=tk.W, pady=8)
        self.job_title_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.job_title_var, width=30).grid(
            row=row, column=1, pady=8, padx=(10, 0))
        row += 1
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=(30, 0))
        
        ttk.Button(button_frame, text="💾 Save", 
                  command=self.save_member, width=15).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="❌ Cancel", 
                  command=self.window.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def load_member_data(self):
        if self.member:
            self.code_var.set(self.member.member_code)
            self.name_var.set(self.member.name)
            self.phone_var.set(self.member.phone or '')
            self.email_var.set(self.member.email or '')
            self.gender_var.set(self.member.gender or '')
            
            if self.member.date_of_birth:
                self.dob_entry.set_date(self.member.date_of_birth)
            
            self.marital_var.set(self.member.marital_status or '')
            self.occupation_var.set(self.member.occupation or '')
            self.job_title_var.set(self.member.job_title or '')
    
    def save_member(self):
        # Validate required fields
        errors = []
        
        if not self.code_var.get().strip():
            errors.append("Member code is required")
        
        if not self.name_var.get().strip():
            errors.append("Full name is required")
        
        # Check for duplicate member code (only for new members or if code changed)
        if not self.member or (self.member and self.code_var.get().strip() != self.member.member_code):
            check_query = "SELECT id FROM members WHERE member_code = %s"
            result = db.execute_query(check_query, (self.code_var.get().strip(),), fetch=True)
            if result:
                errors.append(f"Member code '{self.code_var.get().strip()}' already exists")
        
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
        
        try:
            # Prepare member data
            member_data = {
                'member_code': self.code_var.get().strip(),
                'name': self.name_var.get().strip(),
                'phone': self.phone_var.get().strip() or None,
                'email': self.email_var.get().strip() or None,
                'gender': self.gender_var.get() or None,
                'date_of_birth': self.dob_entry.get_date() if self.dob_entry.get_date() else None,
                'marital_status': self.marital_var.get() or None,
                'occupation': self.occupation_var.get().strip() or None,
                'job_title': self.job_title_var.get().strip() or None
            }
            
            if self.member:
                member_data['id'] = self.member.id
            
            # Save member
            member = Member(**member_data)
            member_id = member.save()
            
            if member_id:
                action = "updated" if self.member else "added"
                messagebox.showinfo("Success", f"✅ Member {action} successfully!")
                self.window.destroy()
                self.callback_window.load_members()
            else:
                messagebox.showerror("Error", "❌ Failed to save member")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")