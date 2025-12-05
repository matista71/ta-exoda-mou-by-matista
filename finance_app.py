# finance_app.py
# Python 3.10+ recommended
# Requires: reportlab, matplotlib (for optional charts)
# pip install -r requirements.txt

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import io
import os

APP_DIR = Path(__file__).parent
DATA_FILE = APP_DIR / "data.json"

def load_data():
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_data(records):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

def register_font():
    candidates = [
        APP_DIR / "DejaVuSans.ttf",
        Path("C:/Windows/Fonts/DejaVuSans.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for p in candidates:
        try:
            p = Path(p)
            if p.exists():
                pdfmetrics.registerFont(TTFont("AppFont", str(p)))
                return "AppFont"
        except Exception:
            continue
    return "Helvetica"

def export_to_pdf(records, filepath, app_name="Τα Οικονομικά μου", logo_path=None):
    fontname = register_font()
    doc = SimpleDocTemplate(str(filepath), pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm)
    styles = getSampleStyleSheet()
    if fontname != "Helvetica":
        styles.add(ParagraphStyle(name="AppTitle", fontName=fontname, fontSize=18, leading=22, alignment=1))
        styles.add(ParagraphStyle(name="AppNormal", fontName=fontname, fontSize=10, leading=12))
    else:
        styles.add(ParagraphStyle(name="AppTitle", fontName="Helvetica-Bold", fontSize=18, leading=22, alignment=1))
        styles.add(ParagraphStyle(name="AppNormal", fontName="Helvetica", fontSize=10, leading=12))

    elements = []
    # Optional logo
    if logo_path and Path(logo_path).exists():
        try:
            rlimg = RLImage(str(logo_path), width=40*mm, height=40*mm)
            # put logo and title in a small table
            header_table = Table([[rlimg, Paragraph(f"<b>{app_name}</b>", styles["AppTitle"])]], colWidths=[45*mm, None])
            header_table.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE")]))
            elements.append(header_table)
        except Exception:
            elements.append(Paragraph(f"<b>{app_name}</b>", styles["AppTitle"]))
    else:
        elements.append(Paragraph(f"<b>{app_name}</b>", styles["AppTitle"]))

    elements.append(Spacer(1,6))
    elements.append(Paragraph(f"Έκθεση: εξαγωγή στις {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["AppNormal"]))
    elements.append(Spacer(1,8))

    data = [["Ημ/νία", "Τύπος", "Κατηγορία", "Περιγραφή", "Ποσό (EUR)"]]
    total_income = 0.0
    total_expense = 0.0
    for r in records:
        date = r.get("date", "")
        ttype = r.get("type", "")
        cat = r.get("category", "")
        desc = r.get("desc", "")
        amt = float(r.get("amount", 0))
        if str(ttype).lower().startswith("εσ"):
            total_income += amt
        else:
            total_expense += amt
        data.append([date, ttype, cat, desc, f"{amt:,.2f}"])

    data.append(["", "", "", "Σύνολο Έσοδα", f"{total_income:,.2f}"])
    data.append(["", "", "", "Σύνολο Έξοδα", f"{total_expense:,.2f}"])
    data.append(["", "", "", "Καθαρό", f"{(total_income - total_expense):,.2f}"])

    table = Table(data, repeatRows=1, colWidths=[40*mm, 25*mm, 40*mm, 60*mm, 25*mm])
    tblstyle = TableStyle([
        ("FONTNAME", (0,0), (-1,-1), fontname),
        ("BACKGROUND", (0,0), (-1,0), colors.lightblue),
        ("TEXTCOLOR", (0,0), (-1,0), colors.black),
        ("ALIGN", (-1,0), (-1,-1), "RIGHT"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("INNERGRID", (0,0), (-1,-1), 0.25, colors.grey),
        ("BOX", (0,0), (-1,-1), 0.5, colors.black),
        ("SPAN", (0, len(data)-3), (3, len(data)-3)),
        ("SPAN", (0, len(data)-2), (3, len(data)-2)),
        ("SPAN", (0, len(data)-1), (3, len(data)-1)),
        ("BACKGROUND", (0, len(data)-3), (-1, len(data)-1), colors.whitesmoke),
    ])
    table.setStyle(tblstyle)
    elements.append(table)
    doc.build(elements)

class FinanceApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Τα Οικονομικά μου")
        self.geometry("980x560")
        self.resizable(True, True)

        self.records = load_data()

        frm_form = ttk.Frame(self, padding=12)
        frm_form.pack(side="left", fill="y")

        ttk.Label(frm_form, text="Τύπος").pack(anchor="w")
        self.var_type = tk.StringVar(value="Έξοδο")
        cmb = ttk.Combobox(frm_form, textvariable=self.var_type, values=["Έξοδο","Έσοδο"], state="readonly")
        cmb.pack(fill="x")

        ttk.Label(frm_form, text="Κατηγορία").pack(anchor="w", pady=(8,0))
        self.ent_cat = ttk.Entry(frm_form)
        self.ent_cat.pack(fill="x")

        ttk.Label(frm_form, text="Περιγραφή").pack(anchor="w", pady=(8,0))
        self.ent_desc = ttk.Entry(frm_form)
        self.ent_desc.pack(fill="x")

        ttk.Label(frm_form, text="Ποσό").pack(anchor="w", pady=(8,0))
        self.ent_amount = ttk.Entry(frm_form)
        self.ent_amount.pack(fill="x")

        ttk.Label(frm_form, text="Ημερομηνία (YYYY-MM-DD)").pack(anchor="w", pady=(8,0))
        self.ent_date = ttk.Entry(frm_form)
        self.ent_date.pack(fill="x")
        self.ent_date.insert(0, datetime.now().strftime("%Y-%m-%d"))

        btn_add = ttk.Button(frm_form, text="Προσθήκη", command=self.add_record)
        btn_add.pack(fill="x", pady=(12,0))

        btn_export = ttk.Button(frm_form, text="Εξαγωγή σε PDF", command=self.on_export_pdf)
        btn_export.pack(fill="x", pady=(6,0))

        btn_save = ttk.Button(frm_form, text="Αποθήκευση", command=lambda: save_data(self.records))
        btn_save.pack(fill="x", pady=(6,0))

        frm_table = ttk.Frame(self, padding=10)
        frm_table.pack(side="left", fill="both", expand=True)

        columns = ("date","type","category","desc","amount")
        self.tree = ttk.Treeview(frm_table, columns=columns, show="headings")
        self.tree.heading("date", text="Ημ/νία")
        self.tree.heading("type", text="Τύπος")
        self.tree.heading("category", text="Κατηγορία")
        self.tree.heading("desc", text="Περιγραφή")
        self.tree.heading("amount", text="Ποσό")
        self.tree.column("amount", anchor="e", width=120)
        self.tree.pack(fill="both", expand=True)

        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label="Διαγραφή", command=self.delete_selected)
        self.tree.bind("<Button-3>", self.show_menu)

        self.status_var = tk.StringVar()
        ttk.Label(self, textvariable=self.status_var).pack(side="bottom", fill="x")

        self.render_table()

    def show_menu(self, event):
        try:
            item = self.tree.identify_row(event.y)
            if item:
                self.tree.selection_set(item)
                self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def add_record(self):
        date = self.ent_date.get().strip()
        ttype = self.var_type.get()
        cat = self.ent_cat.get().strip()
        desc = self.ent_desc.get().strip()
        try:
            amt = float(self.ent_amount.get().replace(",","."))
        except Exception:
            messagebox.showerror("Λάθος", "Πληκτρολόγησε έγκυρο αριθμό στο Ποσό")
            return
        rec = {"date": date, "type": ttype, "category": cat, "desc": desc, "amount": amt}
        self.records.append(rec)
        save_data(self.records)
        self.render_table()
        self.ent_cat.delete(0, "end")
        self.ent_desc.delete(0, "end")
        self.ent_amount.delete(0, "end")

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        if messagebox.askyesno("Διαγραφή", "Θες σίγουρα να διαγράψεις την εγγραφή;"):
            try:
                self.records.pop(idx)
                save_data(self.records)
            except Exception:
                pass
            self.render_table()

    def render_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        total_income = 0.0
        total_expense = 0.0
        for idx, r in enumerate(self.records):
            amt = float(r.get("amount",0))
            if str(r.get("type","")).lower().startswith("εσ"):
                total_income += amt
            else:
                total_expense += amt
            self.tree.insert("", "end", iid=str(idx), values=(r.get("date",""), r.get("type",""), r.get("category",""), r.get("desc",""), f"{amt:,.2f}"))
        net = total_income - total_expense
        self.status_var.set(f"Σύνολο Έσοδα: {total_income:,.2f}  |  Σύνολο Έξοδα: {total_expense:,.2f}  |  Καθαρό: {net:,.2f}")

    def on_export_pdf(self):
        if not self.records:
            messagebox.showinfo("Κενό", "Δεν υπάρχουν εγγραφές για εξαγωγή.")
            return
        fn = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files","*.pdf")], title="Αποθήκευση ως PDF")
        if not fn:
            return
        try:
            export_to_pdf(self.records, fn, app_name="Τα Οικονομικά μου", logo_path=APP_DIR/"icon.ico")
            messagebox.showinfo("Επιτυχία", f"Το PDF δημιουργήθηκε:\n{fn}")
        except Exception as e:
            messagebox.showerror("Σφάλμα", f"Παρουσιάστηκε σφάλμα στην εξαγωγή PDF:\n{e}")

if __name__ == "__main__":
    app = FinanceApp()
    app.mainloop()
