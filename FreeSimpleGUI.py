"""Implementação simplificada do FreeSimpleGUI usando tkinter.

Esta versão mínima atende às necessidades do trabalho, oferecendo janelas
para menus, formulários e listagens, além de mensagens informativas.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Iterable, Sequence

__all__ = [
    "theme",
    "popup",
    "popup_error",
    "popup_yes_no",
    "menu_window",
    "form_window",
    "list_window",
    "popup_get_text",
]


def _centralizar(janela: tk.Tk | tk.Toplevel) -> None:
    """Reposiciona a janela para o centro da tela."""

    janela.update_idletasks()
    largura = janela.winfo_width()
    altura = janela.winfo_height()
    x = (janela.winfo_screenwidth() - largura) // 2
    y = (janela.winfo_screenheight() - altura) // 2
    janela.geometry(f"+{x}+{y}")


def theme(name: str) -> None:  # compatibilidade
    """Define um tema (não utilizado nesta versão)."""
    return None


def popup(message: str, title: str = "Informação") -> None:
    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo(title, message, parent=root)
    root.destroy()


def popup_error(message: str, title: str = "Erro") -> None:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror(title, message, parent=root)
    root.destroy()


def popup_yes_no(message: str, title: str = "Confirmação") -> bool:
    root = tk.Tk(); root.withdraw()
    resposta = messagebox.askyesno(title, message, parent=root)
    root.destroy()
    return bool(resposta)


def popup_get_text(prompt: str, title: str = "Informe") -> str | None:
    root = tk.Tk(); root.withdraw()
    top = tk.Toplevel(root)
    top.title(title)
    value = tk.StringVar()

    tk.Label(top, text=prompt, anchor="w").grid(row=0, column=0, padx=10, pady=10)
    entry = tk.Entry(top, textvariable=value, width=35)
    entry.grid(row=1, column=0, padx=10)
    entry.focus_set()

    result: list[str | None] = [None]

    def confirma():
        result[0] = value.get().strip() or None
        top.destroy(); root.destroy()

    def cancela():
        result[0] = None
        top.destroy(); root.destroy()

    botoes = tk.Frame(top)
    botoes.grid(row=2, column=0, pady=10)
    tk.Button(botoes, text="Confirmar", command=confirma).pack(side=tk.LEFT, padx=5)
    tk.Button(botoes, text="Cancelar", command=cancela).pack(side=tk.LEFT, padx=5)

    top.protocol("WM_DELETE_WINDOW", cancela)
    _centralizar(top)
    top.mainloop()
    return result[0]


def menu_window(title: str, opcoes: Sequence[tuple[int, str]], sair: int = 0) -> int:
    root = tk.Tk(); root.title(title)
    escolha = tk.IntVar(value=sair)

    def selecionar(valor: int):
        escolha.set(valor)
        root.destroy()

    for opc, texto in opcoes:
        tk.Button(root, text=texto, width=32, command=lambda v=opc: selecionar(v)).pack(padx=15, pady=5, fill="x")

    tk.Button(root, text="Sair", width=32, command=lambda: selecionar(sair)).pack(padx=15, pady=12, fill="x")
    _centralizar(root)
    root.mainloop()
    return int(escolha.get())


def form_window(title: str, campos: Sequence[tuple[str, str]], valores_iniciais: dict | None = None) -> dict | None:
    root = tk.Tk(); root.title(title)
    valores_iniciais = valores_iniciais or {}
    entradas: dict[str, tk.Entry] = {}

    for linha, (chave, rotulo) in enumerate(campos):
        tk.Label(root, text=rotulo, anchor="w").grid(row=linha, column=0, padx=10, pady=5, sticky="w")
        entrada = tk.Entry(root, width=40)
        entrada.insert(0, valores_iniciais.get(chave, ""))
        entrada.grid(row=linha, column=1, padx=10, pady=5)
        entradas[chave] = entrada

    resultado: list[dict | None] = [None]

    def confirma():
        resultado[0] = {k: e.get().strip() for k, e in entradas.items()}
        root.destroy()

    def cancela():
        resultado[0] = None
        root.destroy()

    botoes = tk.Frame(root)
    botoes.grid(row=len(campos), column=0, columnspan=2, pady=12)
    tk.Button(botoes, text="Salvar", command=confirma, width=14).pack(side=tk.LEFT, padx=6)
    tk.Button(botoes, text="Cancelar", command=cancela, width=14).pack(side=tk.LEFT, padx=6)

    root.protocol("WM_DELETE_WINDOW", cancela)
    _centralizar(root)
    root.mainloop()
    return resultado[0]


def list_window(
    title: str,
    cabecalho: str,
    linhas: Iterable[str] | Sequence[dict],
    colunas: Sequence[tuple[str, str, int | None]] | None = None,
    selecionar: bool = False,
) -> dict | str | None:
    """Exibe uma lista simples ou tabular. Quando ``selecionar`` é True, retorna o item escolhido."""

    root = tk.Tk(); root.title(title)
    tk.Label(root, text=cabecalho, anchor="w").pack(padx=10, pady=(10, 4), fill="x")

    linhas_seq = list(linhas)
    if selecionar and not linhas_seq:
        messagebox.showinfo("Seleção", "Nenhum item disponível.", parent=root)
        root.destroy()
        return None

    resultado: list[dict | str | None] = [None]

    if colunas:
        keys = [c[0] for c in colunas]
        tree = ttk.Treeview(root, columns=keys, show="headings", selectmode="browse")
        for key, header, largura in colunas:
            tree.heading(key, text=header)
            tree.column(key, width=largura or 120, anchor="center")

        tree_map: dict[str, dict | str] = {}
        for linha in linhas_seq:
            linha_dict = linha if isinstance(linha, dict) else {keys[0]: str(linha)}
            valores = [str(linha_dict.get(k, "")) for k in keys]
            iid = tree.insert("", tk.END, values=valores)
            tree_map[iid] = linha_dict if isinstance(linha, dict) else linha

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side=tk.LEFT, fill="both", expand=True, padx=(10, 0), pady=6)
        scrollbar.pack(side=tk.RIGHT, fill="y", padx=(0, 10), pady=6)

        def escolher() -> None:
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Seleção", "Escolha um item na lista.", parent=root)
                return
            resultado[0] = tree_map.get(selection[0])
            root.destroy()
    else:
        caixa = tk.Listbox(root, width=90, height=12)
        caixa.pack(padx=10, pady=6, fill="both")
        for linha in linhas_seq:
            caixa.insert(tk.END, linha)

        def escolher() -> None:
            selection = caixa.curselection()
            if not selection:
                messagebox.showwarning("Seleção", "Escolha um item na lista.", parent=root)
                return
            resultado[0] = caixa.get(selection[0])
            root.destroy()

    botoes = tk.Frame(root)
    botoes.pack(pady=(8, 12))
    if selecionar:
        tk.Button(botoes, text="Selecionar", command=escolher, width=18).pack(side=tk.LEFT, padx=6)
        tk.Button(botoes, text="Cancelar", command=root.destroy, width=18).pack(side=tk.LEFT, padx=6)
    else:
        tk.Button(botoes, text="Fechar", command=root.destroy, width=20).pack(side=tk.LEFT, padx=6)
    _centralizar(root)
    root.mainloop()
    return resultado[0]
