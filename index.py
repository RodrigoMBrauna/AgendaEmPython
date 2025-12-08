import sqlite3
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

# --- Camada de Banco de Dados (Backend) ---
class BancoDeDados:
    def __init__(self, db_name="contatos.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.criar_tabela()

    def criar_tabela(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS contatos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                telefone TEXT,
                email TEXT
            )
        """)
        self.conn.commit()

    def adicionar(self, nome, telefone, email):
        self.cursor.execute("INSERT INTO contatos (nome, telefone, email) VALUES (?, ?, ?)", (nome, telefone, email))
        self.conn.commit()

    def listar(self):
        self.cursor.execute("SELECT * FROM contatos")
        return self.cursor.fetchall()

    def atualizar(self, id_contato, nome, telefone, email):
        self.cursor.execute("UPDATE contatos SET nome = ?, telefone = ?, email = ? WHERE id = ?", (nome, telefone, email, id_contato))
        self.conn.commit()

    def deletar(self, id_contato):
        self.cursor.execute("DELETE FROM contatos WHERE id = ?", (id_contato,))
        self.conn.commit()

    def fechar(self):
        self.conn.close()

# --- Camada de Interface Gráfica (Frontend) ---
class AgendaApp:
    def __init__(self, root):
        self.db = BancoDeDados()
        self.root = root
        self.root.title("Agenda de Contatos")
        self.root.geometry("600x450")

        # Variáveis de Texto
        self.var_nome = tk.StringVar()
        self.var_telefone = tk.StringVar()
        self.var_email = tk.StringVar()

        # --- Frames (Áreas da tela) ---
        frame_inputs = tk.LabelFrame(self.root, text="Dados do Contato", padx=10, pady=10)
        frame_inputs.pack(fill="x", padx=10, pady=5)

        frame_botoes = tk.Frame(self.root)
        frame_botoes.pack(fill="x", padx=10, pady=5)

        frame_lista = tk.Frame(self.root)
        frame_lista.pack(fill="both", expand=True, padx=10, pady=5)

        # --- Campos de Entrada ---
        tk.Label(frame_inputs, text="Nome:").grid(row=0, column=0, sticky="w")
        tk.Entry(frame_inputs, textvariable=self.var_nome, width=30).grid(row=0, column=1, padx=5)

        tk.Label(frame_inputs, text="Telefone:").grid(row=0, column=2, sticky="w")
        tk.Entry(frame_inputs, textvariable=self.var_telefone, width=20).grid(row=0, column=3, padx=5)

        tk.Label(frame_inputs, text="Email:").grid(row=1, column=0, sticky="w", pady=5)
        tk.Entry(frame_inputs, textvariable=self.var_email, width=30).grid(row=1, column=1, padx=5, pady=5)

        # --- Botões ---
        tk.Button(frame_botoes, text="Adicionar", command=self.add_contato, bg="#d9fdd3").pack(side="left", padx=5)
        tk.Button(frame_botoes, text="Atualizar Selecionado", command=self.update_contato, bg="#fff4cc").pack(side="left", padx=5)
        tk.Button(frame_botoes, text="Deletar Selecionado", command=self.delete_contato, bg="#ffcccb").pack(side="left", padx=5)
        tk.Button(frame_botoes, text="Limpar Campos", command=self.limpar_campos).pack(side="right", padx=5)

        # --- Tabela (Treeview) ---
        columns = ("ID", "Nome", "Telefone", "Email")
        self.tree = ttk.Treeview(frame_lista, columns=columns, show="headings")
        
        # Configurar cabeçalhos e largura das colunas
        self.tree.heading("ID", text="ID")
        self.tree.column("ID", width=30)
        self.tree.heading("Nome", text="Nome")
        self.tree.column("Nome", width=150)
        self.tree.heading("Telefone", text="Telefone")
        self.tree.column("Telefone", width=100)
        self.tree.heading("Email", text="Email")
        self.tree.column("Email", width=150)

        self.tree.pack(fill="both", expand=True)

        # Evento de clique na lista (para preencher os campos automaticamente)
        self.tree.bind("<<TreeviewSelect>>", self.selecionar_item)

        # Carregar dados iniciais
        self.carregar_lista()

    def limpar_campos(self):
        self.var_nome.set("")
        self.var_telefone.set("")
        self.var_email.set("")
        # Remove a seleção da tabela
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection()[0])

    def carregar_lista(self):
        # Limpa a tabela atual
        for row in self.tree.get_children():
            self.tree.delete(row)
        # Busca do banco e insere
        for contato in self.db.listar():
            self.tree.insert("", "end", values=contato)

    def selecionar_item(self, event):
        selecao = self.tree.selection()
        if selecao:
            item = self.tree.item(selecao[0])
            dados = item['values']
            # Preenche os inputs com os dados da linha clicada
            self.var_nome.set(dados[1])
            self.var_telefone.set(dados[2])
            self.var_email.set(dados[3])

    def add_contato(self):
        if self.var_nome.get():
            self.db.adicionar(self.var_nome.get(), self.var_telefone.get(), self.var_email.get())
            self.carregar_lista()
            self.limpar_campos()
            messagebox.showinfo("Sucesso", "Contato adicionado!")
        else:
            messagebox.showwarning("Erro", "O campo Nome é obrigatório.")

    def update_contato(self):
        selecao = self.tree.selection()
        if not selecao:
            messagebox.showwarning("Aviso", "Selecione um contato na lista para atualizar.")
            return
        
        id_contato = self.tree.item(selecao[0])['values'][0]
        self.db.atualizar(id_contato, self.var_nome.get(), self.var_telefone.get(), self.var_email.get())
        self.carregar_lista()
        self.limpar_campos()
        messagebox.showinfo("Sucesso", "Contato atualizado!")

    def delete_contato(self):
        selecao = self.tree.selection()
        if not selecao:
            messagebox.showwarning("Aviso", "Selecione um contato na lista para deletar.")
            return

        id_contato = self.tree.item(selecao[0])['values'][0]
        confirmar = messagebox.askyesno("Confirmar", "Tem certeza que deseja deletar este contato?")
        if confirmar:
            self.db.deletar(id_contato)
            self.carregar_lista()
            self.limpar_campos()

if __name__ == "__main__":
    root = tk.Tk()
    app = AgendaApp(root)
    root.mainloop()
