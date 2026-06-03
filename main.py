import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc

def get_db_connection():
    try:
        conn_str = (
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=DESKTOP-RE1GC39\\SQLEXPRESS;"  
            "DATABASE=WOMENSCLOTHING;"          
            "Trusted_Connection=yes;"
        )
        return pyodbc.connect(conn_str)
    except Exception as e:
        messagebox.showerror("Connection Error", f"Could not connect to database:\n{e}")
        return None

class DBAdminPanel:
    def __init__(self, root):
        self.root = root
        self.root.title("Dynamic Enterprise Inventory & Customer Manager")
        self.root.geometry("1100x700")
        
        # Base UI Theme styling configuration
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Danger.TButton", foreground="white", background="#d9534f", font=('Helvetica', 9, 'bold'))
        style.map("Danger.TButton", background=[('active', '#c9302c')])
        
        # Root Application Master Notebook Layout (Tabs Container)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)
        
        # Build individual independent instances inside tabs
        self.customer_tab = ttk.Frame(self.notebook)
        self.product_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.customer_tab, text=" 👥 Manage Customers ")
        self.notebook.add(self.product_tab, text=" 📦 Manage Products ")
        
        # Initialize dynamic sub-modules attached to corresponding tables
        self.cust_manager = TableManager(self.customer_tab, table_name="Customers")
        self.prod_manager = TableManager(self.product_tab, table_name="Products")

class TableManager:
    def __init__(self, parent_frame, table_name):
        self.parent = parent_frame
        self.table_name = table_name
        
        # 1. Inspect physical layout variables from schema catalog
        self.columns = self.get_schema_columns()
        if not self.columns:
            lbl = ttk.Label(parent_frame, text=f"⚠️ Initialization Error: Table '{table_name}' could not be mapped.", font=("Helvetica", 12, "bold"))
            lbl.pack(pady=50)
            return
            
        self.pk_col = self.columns[0] # Maps index 0 as target table identifier primary key
        
        # 2. Master Structural Layout View Frames
        self.form_frame = ttk.LabelFrame(parent_frame, text=f" Edit {table_name} Entry Details ")
        self.form_frame.pack(side="top", fill="x", padx=15, pady=10)
        
        self.table_frame = ttk.LabelFrame(parent_frame, text=f" Live DB Inventory Records: {table_name} ")
        self.table_frame.pack(side="bottom", fill="both", expand=True, padx=15, pady=10)
        
        # 3. Dynamic Field Input Generators
        self.entries = {}
        row = 0
        for i, col_name in enumerate(self.columns):
            row, col = divmod(i, 4)
            
            lbl = ttk.Label(self.form_frame, text=f"{col_name}:")
            lbl.grid(row=row, column=col*2, padx=8, pady=8, sticky="e")
            
            entry = ttk.Entry(self.form_frame, width=20)
            entry.grid(row=row, column=col*2+1, padx=8, pady=8, sticky="w")
            self.entries[col_name] = entry
            
        # Freeze editing pathing for primary structural key indices
        self.entries[self.pk_col].config(state="readonly")
        
        # 4. Action Command Execution Buttons Interface
        self.btn_frame = ttk.Frame(self.form_frame)
        self.btn_frame.grid(row=row+1, column=0, columnspan=8, pady=15)
        
        ttk.Button(self.btn_frame, text="🔄 Refresh Table Data", command=self.load_data).pack(side="left", padx=10)
        ttk.Button(self.btn_frame, text="💾 Save/Update Changes", command=self.update_record).pack(side="left", padx=10)
        ttk.Button(self.btn_frame, text="❌ Delete False Record", command=self.delete_record, style="Danger.TButton").pack(side="left", padx=10)
        ttk.Button(self.btn_frame, text="🧹 Clear Selection", command=self.clear_form).pack(side="left", padx=10)
        
        # 5. Output Treeview Dynamic Layout Builder
        self.tree = ttk.Treeview(self.table_frame, columns=self.columns, show="headings")
        for col_name in self.columns:
            self.tree.heading(col_name, text=col_name)
           
            # Flexible space styling logic constraints
            if col_name in ["Phone", "Email", "ProductName","DivisionName" ,"DepartmentName","UnitPrice" ]:
                col_width = 180  
            elif col_name in ["CustomerID", "Clothing ID"]:
                col_width = 100  
            else:
                col_width = 120  
            self.tree.column(col_name, width=col_width, anchor="center")
            
        scroll = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)
        self.load_data()

    def get_schema_columns(self):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME = '{self.table_name}' ORDER BY ORDINAL_POSITION
            """)
            cols = [row[0] for row in cursor.fetchall()]
            conn.close()
            return cols
        return []

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            query = f"SELECT {', '.join(self.columns)} FROM {self.table_name}"
            try:
                cursor.execute(query)
                for row in cursor.fetchall():
                    cleaned_row = []
                    for col_name, item in zip(self.columns, row):
                        if item is None:
                            cleaned_row.append("")
                        elif "Date" in col_name:
                            cleaned_row.append(str(item)[:10])
                        else:
                            cleaned_row.append(str(item))
                    self.tree.insert("", "end", values=cleaned_row)
            except Exception as e:
                messagebox.showerror("Query Error", f"Failed to retrieve data from {self.table_name}:\n{e}")
            finally:
                conn.close()

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected: return
        
        row_values = self.tree.item(selected, "values")
        for col_name, val in zip(self.columns, row_values):
            self.entries[col_name].config(state="normal")
            self.entries[col_name].delete(0, tk.END)
            self.entries[col_name].insert(0, val)
            
        self.entries[self.pk_col].config(state="readonly")

    def update_record(self):
        pk_val = self.entries[self.pk_col].get()
        if not pk_val:
            messagebox.showwarning("Select Row", f"Please highlight a record entry item from the {self.table_name} table view below first.")
            return
            
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                set_clause = ", ".join([f"[{col}]=?" for col in self.columns if col != self.pk_col])
                values = [self.entries[col].get() for col in self.columns if col != self.pk_col]
                values.append(pk_val) 
                
                query = f"UPDATE {self.table_name} SET {set_clause} WHERE [{self.pk_col}] = ?"
                cursor.execute(query, values)
                conn.commit()
                messagebox.showinfo("Saved", f"Database {self.table_name} records modified successfully.")
                self.load_data()
                self.clear_form()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to rewrite entry data:\n{e}")
            finally:
                conn.close()

    def delete_record(self):
        pk_val = self.entries[self.pk_col].get()
        if not pk_val:
            messagebox.showwarning("Selection Required", f"Please highlight a record row from the {self.table_name} table to delete.")
            return

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to permanently delete record matching {self.pk_col} = {pk_val} from table '{self.table_name}'?"
        )
        if not confirm:
            return

        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                query = f"DELETE FROM {self.table_name} WHERE [{self.pk_col}] = ?"
                cursor.execute(query, (pk_val,))
                conn.commit()
                messagebox.showinfo("Deleted", f"Record was pulled successfully from {self.table_name} matrix.")
                self.load_data()
                self.clear_form()
            except Exception as e:
                messagebox.showerror("Error", f"Wiping structural record trace failed:\n{e}")
            finally:
                conn.close()

    def clear_form(self):
        # Deselect current table selection highlight
        for selected_item in self.tree.selection():
            self.tree.selection_remove(selected_item)
            
        # Reset data strings inside layout entries safely
        for col_name in self.columns:
            self.entries[col_name].config(state="normal")
            self.entries[col_name].delete(0, tk.END)
            
        # Re-lock primary parameter constraints
        self.entries[self.pk_col].config(state="readonly")


if __name__ == "__main__":
    root = tk.Tk()
    app = DBAdminPanel(root)
    root.mainloop()
