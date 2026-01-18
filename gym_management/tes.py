# Create test.py

import tkinter as tk
from tkinter import ttk, messagebox

def test_form():
    root = tk.Tk()
    root.title("Form Test")
    root.geometry("400x300")
    
    def open_form():
        form = tk.Toplevel(root)
        form.title("Test Form")
        form.geometry("300x200")
        ttk.Label(form, text="Form opened successfully!").pack(pady=50)
    
    ttk.Label(root, text="Click button to open form", 
             font=('Helvetica', 14)).pack(pady=50)
    
    ttk.Button(root, text="Open Form", command=open_form,
              width=20).pack(pady=20)
    
    root.mainloop()

if __name__ == "__main__":
    test_form()