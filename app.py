import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import csv
import re

FILE_NAME = "contacts.json"


class ContactBook:
    def __init__(self, root):
        self.root = root
        self.root.title("Store Contact Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f4f7fb")

        self.contacts = []
        self.selected_store = None

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh_tree())

        title = tk.Label(
            root,
            text="📘 Store Contact Management System",
            font=("Arial", 24, "bold"),
            bg="#f4f7fb"
        )
        title.pack(pady=10)

        # Search Section
        search_frame = tk.Frame(root, bg="#f4f7fb")
        search_frame.pack(fill="x", padx=15)

        tk.Label(
            search_frame,
            text="Search",
            bg="#f4f7fb",
            font=("Arial", 11, "bold")
        ).pack(anchor="w")

        tk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=40,
            font=("Arial", 11)
        ).pack(anchor="w")

        # Form
        form = tk.Frame(root, bg="#f4f7fb")
        form.pack(pady=15)

        labels = ["Store Name", "Phone", "Email", "Address"]

        for i, text in enumerate(labels):
            tk.Label(
                form,
                text=text,
                bg="#f4f7fb",
                font=("Arial", 11, "bold")
            ).grid(row=0, column=i, padx=5)

        self.store_entry = tk.Entry(form, width=25)
        self.phone_entry = tk.Entry(form, width=20)
        self.email_entry = tk.Entry(form, width=25)
        self.address_entry = tk.Entry(form, width=35)

        self.store_entry.grid(row=1, column=0, padx=5)
        self.phone_entry.grid(row=1, column=1, padx=5)
        self.email_entry.grid(row=1, column=2, padx=5)
        self.address_entry.grid(row=1, column=3, padx=5)

        # Buttons
        btn_frame = tk.Frame(root, bg="#f4f7fb")
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame,
            text="➕ Add",
            bg="#16a34a",
            fg="white",
            width=15,
            command=self.add_contact
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            btn_frame,
            text="✏ Update",
            bg="#2563eb",
            fg="white",
            width=15,
            command=self.update_contact
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            btn_frame,
            text="🗑 Delete",
            bg="#dc2626",
            fg="white",
            width=15,
            command=self.delete_contact
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            btn_frame,
            text="🧹 Clear",
            bg="#64748b",
            fg="white",
            width=15,
            command=self.clear_fields
        ).grid(row=0, column=3, padx=5)

        tk.Button(
            btn_frame,
            text="📤 Export CSV",
            bg="#7c3aed",
            fg="white",
            width=15,
            command=self.export_csv
        ).grid(row=0, column=4, padx=5)

        # Table
        table_frame = tk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("Store", "Phone", "Email", "Address")

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.tree.heading(col, text=col)

        self.tree.column("Store", width=200)
        self.tree.column("Phone", width=120)
        self.tree.column("Email", width=250)
        self.tree.column("Address", width=350)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.select_contact)

        # Status Bar
        self.status = tk.Label(
            root,
            text="Total Stores: 0",
            anchor="w",
            bg="#dbeafe",
            font=("Arial", 10, "bold")
        )

        self.status.pack(fill="x", side="bottom")

        root.bind("<Delete>", lambda e: self.delete_contact())
        root.bind("<Escape>", lambda e: self.clear_fields())

        self.load_contacts()
        self.refresh_tree()

    def validate(self, store, phone, email, address):
        if not all([store, phone, email, address]):
            messagebox.showerror("Error", "All fields are required.")
            return False

        if not phone.isdigit() or len(phone) != 10:
            messagebox.showerror(
                "Error",
                "Phone must be exactly 10 digits."
            )
            return False

        email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

        if not re.match(email_pattern, email):
            messagebox.showerror(
                "Error",
                "Enter a valid email address."
            )
            return False

        return True

    def add_contact(self):
        store = self.store_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_entry.get().strip()

        if not self.validate(store, phone, email, address):
            return

        for contact in self.contacts:

            # Store Name must be unique
            if contact["store"].lower() == store.lower():
                messagebox.showerror(
                    "Duplicate",
                    "Store name already exists."
                )
                return

            # Phone Number must be unique
            if contact["phone"] == phone:
                messagebox.showerror(
                    "Duplicate",
                    "Phone number already exists."
                )
                return

        self.contacts.append({
            "store": store,
            "phone": phone,
            "email": email,       # Duplicate allowed
            "address": address    # Duplicate allowed
        })

        self.sort_contacts()
        self.save_contacts()
        self.refresh_tree()
        self.clear_fields()

    def update_contact(self):
        if not self.selected_store:
            messagebox.showwarning(
                "Warning",
                "Select a contact first."
            )
            return

        store = self.store_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_entry.get().strip()

        if not self.validate(store, phone, email, address):
            return

        for contact in self.contacts:
            if contact["store"] != self.selected_store:

                if contact["store"].lower() == store.lower():
                    messagebox.showerror(
                        "Duplicate",
                        "Store name already exists."
                    )
                    return

                if contact["phone"] == phone:
                    messagebox.showerror(
                        "Duplicate",
                        "Phone number already exists."
                    )
                    return

        for contact in self.contacts:
            if contact["store"] == self.selected_store:
                contact["store"] = store
                contact["phone"] = phone
                contact["email"] = email
                contact["address"] = address
                break

        self.sort_contacts()
        self.save_contacts()
        self.refresh_tree()
        self.clear_fields()

    def delete_contact(self):
        if not self.selected_store:
            messagebox.showwarning(
                "Warning",
                "Select a contact first."
            )
            return

        if messagebox.askyesno(
            "Delete",
            "Delete selected contact?"
        ):
            self.contacts = [
                c for c in self.contacts
                if c["store"] != self.selected_store
            ]

            self.save_contacts()
            self.refresh_tree()
            self.clear_fields()

    def select_contact(self, event=None):
        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(selected[0])["values"]

        self.selected_store = values[0]

        self.store_entry.delete(0, tk.END)
        self.store_entry.insert(0, values[0])

        self.phone_entry.delete(0, tk.END)
        self.phone_entry.insert(0, values[1])

        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, values[2])

        self.address_entry.delete(0, tk.END)
        self.address_entry.insert(0, values[3])

    def clear_fields(self):
        self.selected_store = None

        self.store_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.address_entry.delete(0, tk.END)

    def sort_contacts(self):
        self.contacts.sort(
            key=lambda x: x["store"].lower()
        )

    def refresh_tree(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        keyword = self.search_var.get().lower()

        count = 0

        for contact in self.contacts:

            if (
                keyword in contact["store"].lower()
                or keyword in contact["phone"]
                or keyword in contact["email"].lower()
                or keyword in contact["address"].lower()
            ):

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        contact["store"],
                        contact["phone"],
                        contact["email"],
                        contact["address"]
                    )
                )

                count += 1

        self.status.config(
            text=f"Showing {count} of {len(self.contacts)} Stores"
        )

    def export_csv(self):
        if not self.contacts:
            messagebox.showwarning(
                "Warning",
                "No contacts to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not file_path:
            return

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow(
                ["Store", "Phone", "Email", "Address"]
            )

            for contact in self.contacts:
                writer.writerow([
                    contact["store"],
                    contact["phone"],
                    contact["email"],
                    contact["address"]
                ])

        messagebox.showinfo(
            "Success",
            "CSV exported successfully."
        )

    def save_contacts(self):
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(
                self.contacts,
                file,
                indent=4
            )

    def load_contacts(self):
        if os.path.exists(FILE_NAME):
            try:
                with open(FILE_NAME, "r", encoding="utf-8") as file:
                    self.contacts = json.load(file)
            except:
                self.contacts = []


if __name__ == "__main__":
    root = tk.Tk()
    app = ContactBook(root)
    root.mainloop()