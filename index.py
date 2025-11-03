from dataclasses import dataclass, asdict
from typing import List, Optional
import itertools
import tkinter as tk
from tkinter import messagebox, scrolledtext

@dataclass
class Contact:
    id: int
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    notes: Optional[str] = None

    def matches(self, term: str) -> bool:
        term_lower = term.lower()
        return (
            term_lower in self.name.lower()
            or (self.phone and term_lower in self.phone.lower())
            or (self.email and term_lower in self.email.lower())
            or (self.notes and term_lower in self.notes.lower())
        )

class Agenda:
    def __init__(self):
        self._contacts: List[Contact] = []
        self._id_counter = itertools.count(1)

    def register(self, name: str, phone: Optional[str] = None,
                 email: Optional[str] = None, notes: Optional[str] = None) -> Contact:
        contact = Contact(id=next(self._id_counter), name=name.strip(),
                          phone=(phone.strip() if phone else None),
                          email=(email.strip() if email else None),
                          notes=(notes.strip() if notes else None))
        self._contacts.append(contact)
        return contact

    def find_by_id(self, contact_id: int) -> Optional[Contact]:
        for c in self._contacts:
            if c.id == contact_id:
                return c
        return None

    def update(self, contact_id: int, name: Optional[str] = None,
               phone: Optional[str] = None, email: Optional[str] = None,
               notes: Optional[str] = None) -> bool:
        c = self.find_by_id(contact_id)
        if not c:
            return False
        if name is not None and name.strip() != "":
            c.name = name.strip()
        if phone is not None:
            c.phone = phone.strip() or None
        if email is not None:
            c.email = email.strip() or None
        if notes is not None:
            c.notes = notes.strip() or None
        return True

    def delete(self, contact_id: int) -> bool:
        c = self.find_by_id(contact_id)
        if not c:
            return False
        self._contacts.remove(c)
        return True

    def search(self, term: str) -> List[Contact]:
        term = term.strip()
        if term == "":
            return []
        return [c for c in self._contacts if c.matches(term)]

    def list_all(self) -> List[Contact]:
        return list(self._contacts)

# --- GUI ---

class AgendaGUI(tk.Tk):
    def __init__(self, agenda: Agenda):
        super().__init__()
        self.title("Agenda")
        self.geometry("800x450")
        self.agenda = agenda
        self.shown_contacts: List[Contact] = []

        # Left: listbox
        left_frame = tk.Frame(self)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=8, pady=8, expand=False)

        tk.Label(left_frame, text="Contatos").pack(anchor="w")
        self.listbox = tk.Listbox(left_frame, width=40, height=25)
        self.listbox.pack(fill=tk.BOTH, expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        btn_frame = tk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=4)
        tk.Button(btn_frame, text="Atualizar / Listar tudo", command=self.refresh_list).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Procurar", command=self.search_dialog).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Limpar campos", command=self.clear_fields).pack(side=tk.LEFT, padx=2)

        # Right: form
        right_frame = tk.Frame(self)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=8, pady=8, expand=True)

        form_frame = tk.Frame(right_frame)
        form_frame.pack(fill=tk.X, anchor="n")

        tk.Label(form_frame, text="Nome *").grid(row=0, column=0, sticky="w")
        self.name_var = tk.StringVar()
        self.name_entry = tk.Entry(form_frame, textvariable=self.name_var, width=50)
        self.name_entry.grid(row=0, column=1, pady=2, sticky="w")

        tk.Label(form_frame, text="Telefone").grid(row=1, column=0, sticky="w")
        self.phone_var = tk.StringVar()
        self.phone_entry = tk.Entry(form_frame, textvariable=self.phone_var, width=50)
        self.phone_entry.grid(row=1, column=1, pady=2, sticky="w")

        tk.Label(form_frame, text="Email").grid(row=2, column=0, sticky="w")
        self.email_var = tk.StringVar()
        self.email_entry = tk.Entry(form_frame, textvariable=self.email_var, width=50)
        self.email_entry.grid(row=2, column=1, pady=2, sticky="w")

        tk.Label(form_frame, text="Notas").grid(row=3, column=0, sticky="nw")
        self.notes_text = scrolledtext.ScrolledText(form_frame, width=38, height=8)
        self.notes_text.grid(row=3, column=1, pady=2, sticky="w")

        # Action buttons
        action_frame = tk.Frame(right_frame)
        action_frame.pack(fill=tk.X, pady=10)
        tk.Button(action_frame, text="Registrar", command=self.on_add).pack(side=tk.LEFT, padx=4)
        tk.Button(action_frame, text="Atualizar", command=self.on_update).pack(side=tk.LEFT, padx=4)
        tk.Button(action_frame, text="Apagar", command=self.on_delete).pack(side=tk.LEFT, padx=4)

        # Details area
        tk.Label(right_frame, text="Detalhes").pack(anchor="w")
        self.details = scrolledtext.ScrolledText(right_frame, height=8, state="disabled")
        self.details.pack(fill=tk.BOTH, expand=True, pady=4)

        self.refresh_list()

    def id_from_listbox_index(self, idx: int) -> Optional[int]:
        if idx < 0 or idx >= len(self.shown_contacts):
            return None
        return self.shown_contacts[idx].id

    def refresh_list(self, contacts: Optional[List[Contact]] = None):
        if contacts is None:
            contacts = self.agenda.list_all()
        self.shown_contacts = contacts
        self.listbox.delete(0, tk.END)
        for c in contacts:
            display = f"[{c.id}] {c.name}"
            self.listbox.insert(tk.END, display)

    def on_select(self, event=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        cid = self.id_from_listbox_index(idx)
        if cid is None:
            return
        c = self.agenda.find_by_id(cid)
        if not c:
            return
        self.fill_form(c)
        self.show_details(c)

    def fill_form(self, c: Contact):
        self.name_var.set(c.name)
        self.phone_var.set(c.phone or "")
        self.email_var.set(c.email or "")
        self.notes_text.delete("1.0", tk.END)
        self.notes_text.insert(tk.END, c.notes or "")

    def clear_fields(self):
        self.name_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        self.notes_text.delete("1.0", tk.END)
        self.details.configure(state="normal")
        self.details.delete("1.0", tk.END)
        self.details.configure(state="disabled")
        self.listbox.selection_clear(0, tk.END)

    def get_selected_contact_id(self) -> Optional[int]:
        sel = self.listbox.curselection()
        if not sel:
            return None
        return self.id_from_listbox_index(sel[0])

    def on_add(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("Validação", "Nome é necessario.")
            return
        phone = self.phone_var.get().strip() or None
        email = self.email_var.get().strip() or None
        notes = self.notes_text.get("1.0", tk.END).strip() or None
        c = self.agenda.register(name, phone, email, notes)
        self.refresh_list()
        # select new
        for i, sc in enumerate(self.shown_contacts):
            if sc.id == c.id:
                self.listbox.selection_clear(0, tk.END)
                self.listbox.selection_set(i)
                self.listbox.see(i)
                break
        messagebox.showinfo("Registrado", f"Contato [{c.id}] {c.name} registrado.")

    def on_update(self):
        cid = self.get_selected_contact_id()
        if cid is None:
            messagebox.showwarning("Selecionar", "Selecione um contato para atualizar.")
            return
        c = self.agenda.find_by_id(cid)
        if not c:
            messagebox.showerror("Error", "Contato não encontrado.")
            return

        new_name = self.name_var.get().strip()
        if not new_name:
            messagebox.showwarning("Validation", "O nome não pode ficar vazio.")
            return

        # Determine params:
        name_param = None
        if new_name != c.name:
            name_param = new_name  # changed name -> update

        # phone/email/notes: if same as current -> None (keep), if different -> value ("" clears)
        phone_val = self.phone_var.get()
        phone_param = None if (phone_val == (c.phone or "")) else phone_val

        email_val = self.email_var.get()
        email_param = None if (email_val == (c.email or "")) else email_val

        notes_val = self.notes_text.get("1.0", tk.END).rstrip("\n")
        notes_param = None if (notes_val == (c.notes or "")) else notes_val

        success = self.agenda.update(cid, name=name_param, phone=phone_param, email=email_param, notes=notes_param)
        if success:
            messagebox.showinfo("Atualização", "Contato atualizado.")
            self.refresh_list()
            # re-select
            for i, sc in enumerate(self.shown_contacts):
                if sc.id == cid:
                    self.listbox.selection_clear(0, tk.END)
                    self.listbox.selection_set(i)
                    self.listbox.see(i)
                    break
            updated = self.agenda.find_by_id(cid)
            if updated:
                self.fill_form(updated)
                self.show_details(updated)
        else:
            messagebox.showerror("Error", "Atualização falhou.")

    def on_delete(self):
        cid = self.get_selected_contact_id()
        if cid is None:
            messagebox.showwarning("Selecionar", "Selecionar contato para apagar.")
            return
        c = self.agenda.find_by_id(cid)
        if not c:
            messagebox.showerror("Error", "Contato não encontrado.")
            return
        if not messagebox.askyesno("Confirme", f"Contato apagado [{c.id}] {c.name}?"):
            return
        if self.agenda.delete(cid):
            messagebox.showinfo("Deletado", "Contato apagado.")
            self.refresh_list()
            self.clear_fields()
        else:
            messagebox.showerror("Error", "Falha para deletar.")

    def search_dialog(self):
        def do_search():
            term = entry.get().strip()
            top.destroy()
            if term == "":
                self.refresh_list()
                return
            results = self.agenda.search(term)
            self.refresh_list(results)
            if not results:
                messagebox.showinfo("Procurar", "Sem resultados encontrados.")
        top = tk.Toplevel(self)
        top.title("Procurar")
        tk.Label(top, text="Procurar termo:").pack(side=tk.LEFT, padx=4, pady=8)
        entry = tk.Entry(top, width=30)
        entry.pack(side=tk.LEFT, padx=4, pady=8)
        entry.focus_set()
        tk.Button(top, text="Procurar", command=do_search).pack(side=tk.LEFT, padx=4, pady=8)
        top.transient(self)
        top.grab_set()
        self.wait_window(top)

    def show_details(self, c: Contact):
        self.details.configure(state="normal")
        self.details.delete("1.0", tk.END)
        data = asdict(c)
        lines = [
            f"ID: {data['id']}",
            f"Nome: {data['name']}",
            f"Telefone: {data['phone'] or ''}",
            f"Email: {data['email'] or ''}",
            f"Notas: {data['notes'] or ''}",
        ]
        self.details.insert(tk.END, "\n".join(lines))
        self.details.configure(state="disabled")

if __name__ == "__main__":
    agenda = Agenda()
    app = AgendaGUI(agenda)
    app.mainloop()