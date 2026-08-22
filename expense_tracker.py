"""
DecodeLabs Industrial Training Kit - Project 2
EXPENSE TRACKER (GUI Edition)

Core requirement from the brief:
    - User enters expense amounts one by one
    - Program accumulates them: total += new_expense
    - Defensive coding: invalid (non-numeric) input must not crash the app
    - A clean way to end / reset the session

This version wraps that exact logic inside a Tkinter desktop interface,
so instead of typing in a plain console loop, the user gets a proper
mini finance-app experience: live running total, a transaction ledger,
delete/undo, and a reset ("kill switch") button.

Author: Zanaira | DecodeLabs Batch 2026
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DecodeLabs | Expense Tracker")
        self.root.geometry("480x620")
        self.root.minsize(440, 560)
        self.root.configure(bg="#eef7f0")

        # ---- STATE (the "accumulator") ----
        self.total = 0.0                 # total = 0  -> initialized OUTSIDE the loop
        self.expenses = []                # keeps (id, label, amount) so we can delete/undo

        self._build_style()
        self._build_header()
        self._build_input_section()
        self._build_ledger_section()
        self._build_footer()

    # ------------------------------------------------------------------ #
    # STYLING
    # ------------------------------------------------------------------ #
    def _build_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background="#ffffff",
            fieldbackground="#ffffff",
            rowheight=30,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI Semibold", 10),
            background="#7a9b6f",
            foreground="white",
        )
        style.map("Treeview", background=[("selected", "#c8e6c0")])

        style.configure(
            "TButton",
            font=("Segoe UI", 10, "bold"),
            padding=6,
        )

    # ------------------------------------------------------------------ #
    # HEADER
    # ------------------------------------------------------------------ #
    def _build_header(self):
        header = tk.Frame(self.root, bg="#7a9b6f", height=90)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="💰 Expense Tracker",
            font=("Segoe UI", 20, "bold"),
            bg="#7a9b6f",
            fg="white",
        ).pack(pady=(14, 0))

        tk.Label(
            header,
            text="DecodeLabs Industrial Training Kit — Project 2",
            font=("Segoe UI", 9),
            bg="#7a9b6f",
            fg="#eaf3e6",
        ).pack()

        # Live running total, always visible
        total_frame = tk.Frame(self.root, bg="#eef7f0")
        total_frame.pack(fill="x", pady=(16, 4))

        tk.Label(
            total_frame,
            text="TOTAL SPENT",
            font=("Segoe UI", 10, "bold"),
            bg="#eef7f0",
            fg="#5b7a52",
        ).pack()

        self.total_label = tk.Label(
            total_frame,
            text="Rs 0.00",
            font=("Segoe UI", 30, "bold"),
            bg="#eef7f0",
            fg="#345c2d",
        )
        self.total_label.pack()

    # ------------------------------------------------------------------ #
    # INPUT SECTION (this is where the accumulator logic gets triggered)
    # ------------------------------------------------------------------ #
    def _build_input_section(self):
        frame = tk.Frame(self.root, bg="#eef7f0")
        frame.pack(fill="x", padx=20, pady=10)

        tk.Label(
            frame, text="Expense name", bg="#eef7f0",
            font=("Segoe UI", 9), fg="#456140", anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.name_entry = tk.Entry(frame, font=("Segoe UI", 11), relief="flat",
                                    highlightthickness=1, highlightcolor="#7a9b6f",
                                    highlightbackground="#c6d9be")
        self.name_entry.grid(row=1, column=0, sticky="ew", ipady=6, padx=(0, 8))
        self.name_entry.insert(0, "e.g. Coffee")

        tk.Label(
            frame, text="Amount (Rs)", bg="#eef7f0",
            font=("Segoe UI", 9), fg="#456140", anchor="w",
        ).grid(row=0, column=1, sticky="w")

        self.amount_entry = tk.Entry(frame, font=("Segoe UI", 11), relief="flat",
                                      highlightthickness=1, highlightcolor="#7a9b6f",
                                      highlightbackground="#c6d9be")
        self.amount_entry.grid(row=1, column=1, sticky="ew", ipady=6)

        frame.columnconfigure(0, weight=2)
        frame.columnconfigure(1, weight=1)

        # Pressing Enter in the amount field also adds the expense
        self.amount_entry.bind("<Return>", lambda e: self.add_expense())
        self.name_entry.bind("<FocusIn>", self._clear_placeholder)

        add_btn = tk.Button(
            self.root, text="＋  Add Expense",
            font=("Segoe UI", 11, "bold"),
            bg="#4f7a45", fg="white", activebackground="#3f6337",
            relief="flat", cursor="hand2", padx=10, pady=8,
            command=self.add_expense,
        )
        add_btn.pack(fill="x", padx=20, pady=(0, 10))

    def _clear_placeholder(self, event):
        if self.name_entry.get() == "e.g. Coffee":
            self.name_entry.delete(0, tk.END)

    # ------------------------------------------------------------------ #
    # LEDGER (transaction list / Treeview)
    # ------------------------------------------------------------------ #
    def _build_ledger_section(self):
        frame = tk.Frame(self.root, bg="#eef7f0")
        frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        tk.Label(
            frame, text="Transactions", bg="#eef7f0",
            font=("Segoe UI", 10, "bold"), fg="#345c2d", anchor="w",
        ).pack(fill="x")

        columns = ("time", "name", "amount")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        self.tree.heading("time", text="Time")
        self.tree.heading("name", text="Expense")
        self.tree.heading("amount", text="Amount")
        self.tree.column("time", width=70, anchor="center")
        self.tree.column("name", width=180, anchor="w")
        self.tree.column("amount", width=100, anchor="e")
        self.tree.pack(fill="both", expand=True, pady=(4, 8))

        btn_frame = tk.Frame(frame, bg="#eef7f0")
        btn_frame.pack(fill="x")

        tk.Button(
            btn_frame, text="🗑 Delete Selected", font=("Segoe UI", 9, "bold"),
            bg="#d9704f", fg="white", relief="flat", cursor="hand2",
            padx=8, pady=6, command=self.delete_selected,
        ).pack(side="left")

        tk.Button(
            btn_frame, text="⟲ Reset All", font=("Segoe UI", 9, "bold"),
            bg="#8a8a8a", fg="white", relief="flat", cursor="hand2",
            padx=8, pady=6, command=self.reset_all,
        ).pack(side="right")

    # ------------------------------------------------------------------ #
    # FOOTER
    # ------------------------------------------------------------------ #
    def _build_footer(self):
        tk.Label(
            self.root,
            text="DecodeLabs • Batch 2026 • Zanaira",
            font=("Segoe UI", 8),
            bg="#eef7f0", fg="#89a281",
        ).pack(pady=(0, 8))

    # ------------------------------------------------------------------ #
    # CORE LOGIC  (Phase 1: Gatekeeper -> Phase 2: Accumulator -> Phase 3: Output)
    # ------------------------------------------------------------------ #
    def add_expense(self):
        name = self.name_entry.get().strip()
        raw_amount = self.amount_entry.get().strip()

        if not name or name == "e.g. Coffee":
            name = "Misc"

        # ---- Defensive coding / "Gatekeeper" step ----
        try:
            amount = float(raw_amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Please enter a valid positive number for the amount.\n"
                "(e.g. 100, 50.5, 20)",
            )
            return

        # ---- Accumulator pattern: total += new_expense ----
        self.total += amount

        entry_id = self.tree.insert(
            "", "end",
            values=(datetime.now().strftime("%H:%M"), name, f"Rs {amount:,.2f}")
        )
        self.expenses.append({"id": entry_id, "name": name, "amount": amount})

        self._refresh_total()

        # Clear inputs for the next entry
        self.name_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.amount_entry.focus_set()

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("No Selection", "Pehle ek transaction select karo delete karne ke liye.")
            return

        for item_id in selected:
            match = next((e for e in self.expenses if e["id"] == item_id), None)
            if match:
                self.total -= match["amount"]
                self.expenses.remove(match)
            self.tree.delete(item_id)

        self._refresh_total()

    def reset_all(self):
        if not self.expenses:
            return
        confirm = messagebox.askyesno("Reset", "Are you sure? This will clear all expenses.")
        if confirm:
            self.total = 0.0
            self.expenses.clear()
            for row in self.tree.get_children():
                self.tree.delete(row)
            self._refresh_total()

    def _refresh_total(self):
        self.total_label.config(text=f"Rs {self.total:,.2f}")
        # subtle color feedback: green when low, orange-ish when high
        if self.total > 5000:
            self.total_label.config(fg="#b5461f")
        else:
            self.total_label.config(fg="#345c2d")


def main():
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
