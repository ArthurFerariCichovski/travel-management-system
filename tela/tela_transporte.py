
from __future__ import annotations

import FreeSimpleGUI as sg

from tela.base import TelaBase


class TelaTransporte(TelaBase):
    def menu(self) -> int:
        opcoes = [
            (1, "Empresas"),
            (2, "Meios de Transporte"),
            (3, "Trechos"),
            (4, "Compra de Trecho"),
        ]
        return sg.menu_window("Transporte", opcoes, sair=0)

    def menu_empresas(self) -> int:
        return sg.menu_window(
            "Empresas",
            ((1, "Incluir"), (2, "Alterar"), (3, "Excluir"), (4, "Listar")),
            sair=0,
        )

    def pega_empresa(self, valores: dict | None = None) -> dict | None:
        return sg.form_window(
            "Empresa",
            (("nome", "Nome"), ("cnpj", "CNPJ (opcional)")),
            valores_iniciais=valores,
        )

    def seleciona_empresa(self, empresas: list[dict]) -> dict | None:
        return sg.list_window(
            "Empresas",
            "Selecione uma empresa",
            empresas,
            colunas=(("nome", "Nome", 220), ("cnpj", "CNPJ", 160)),
            selecionar=True,
        )

    def mostra_empresas(self, empresas: list[dict]) -> None:
        sg.list_window(
            "Empresas",
            "Empresas cadastradas",
            empresas or [{"nome": "(vazio)", "cnpj": "-"}],
            colunas=(("nome", "Nome", 220), ("cnpj", "CNPJ", 160)),
        )

    def menu_meios(self) -> int:
        return sg.menu_window(
            "Meios de Transporte",
            ((1, "Incluir"), (2, "Alterar"), (3, "Excluir"), (4, "Listar")),
            sair=0,
        )

    def pega_meio(self, valores: dict | None = None) -> dict | None:
        return sg.form_window(
            "Meio de Transporte",
            (("codigo", "Código (ex.: AVIAO)"), ("descricao", "Descrição")),
            valores_iniciais=valores,
        )

    def seleciona_meio(self, meios: list[dict]) -> dict | None:
        return sg.list_window(
            "Meios de Transporte",
            "Selecione um meio",
            meios,
            colunas=(("codigo", "Código", 130), ("descricao", "Descrição", 240)),
            selecionar=True,
        )

    def mostra_meios(self, meios: list[dict]) -> None:
        sg.list_window(
            "Meios de Transporte",
            "Lista de meios",
            meios or [{"codigo": "(vazio)", "descricao": "-"}],
            colunas=(("codigo", "Código", 130), ("descricao", "Descrição", 240)),
        )

    def menu_trechos(self) -> int:
        return sg.menu_window(
            "Trechos",
            ((1, "Incluir"), (2, "Alterar"), (3, "Excluir"), (4, "Listar")),
            sair=0,
        )

    def pega_trecho(self, valores: dict | None = None) -> dict | None:
        return sg.form_window(
            "Trecho",
            (
                ("codigo", "Código do trecho"),
                ("origem", "Origem"),
                ("destino", "Destino"),
                ("data", "Data (dd/mm/aaaa)"),
                ("preco", "Preço (R$)"),
                ("empresa_nome", "Empresa"),
                ("meio_codigo", "Meio de transporte"),
            ),
            valores_iniciais=valores,
        )

    def seleciona_trecho(self, trechos: list[dict]) -> dict | None:
        colunas = (
            ("codigo", "Código", 100),
            ("origem", "Origem", 120),
            ("destino", "Destino", 120),
            ("data", "Data", 100),
            ("preco", "Preço", 90),
            ("empresa", "Empresa", 160),
            ("meio", "Meio", 110),
        )
        return sg.list_window("Trechos", "Selecione um trecho", trechos, colunas=colunas, selecionar=True)

    def mostra_trechos(self, trechos: list[dict]) -> None:
        colunas = (
            ("codigo", "Código", 100),
            ("origem", "Origem", 120),
            ("destino", "Destino", 120),
            ("data", "Data", 100),
            ("preco", "Preço", 90),
            ("empresa", "Empresa", 160),
            ("meio", "Meio", 110),
        )
        sg.list_window(
            "Trechos",
            "Lista de trechos",
            trechos or [{"codigo": "(vazio)"}],
            colunas=colunas,
        )

    def menu_compra(self) -> int:
        return sg.menu_window(
            "Compra de Trecho",
            ((1, "Incluir"), (2, "Excluir"), (3, "Listar por Viagem")),
            sair=0,
        )

    def pega_compra(self, valores: dict | None = None) -> dict | None:
        return sg.form_window(
            "Compra de Trecho",
            (("viagem_id", "Id da viagem"), ("trecho_codigo", "Código do trecho"), ("quantidade", "Quantidade (>=1)")),
            valores_iniciais=valores,
        )

    def seleciona_compra(self, compras: list[dict]) -> dict | None:
        colunas = (
            ("viagem", "Viagem", 140),
            ("viagem_id", "Id", 80),
            ("trecho", "Trecho", 90),
            ("origem", "Origem", 120),
            ("destino", "Destino", 120),
            ("data", "Data", 90),
            ("quantidade", "Qtd", 60),
        )
        return sg.list_window("Compras", "Escolha uma compra", compras, colunas=colunas, selecionar=True)

    def mostra_compras(self, compras: list[dict]) -> None:
        colunas = (
            ("viagem", "Viagem", 140),
            ("viagem_id", "Id", 80),
            ("trecho", "Trecho", 90),
            ("origem", "Origem", 120),
            ("destino", "Destino", 120),
            ("data", "Data", 90),
            ("quantidade", "Qtd", 60),
        )
        sg.list_window(
            "Compras de Trecho",
            "Registros de compra",
            compras or [{"viagem": "(vazio)"}],
            colunas=colunas,
        )

    def seleciona_viagem(self, viagens: list[dict]) -> str | None:
        colunas = (
            ("id", "ID", 80),
            ("nome", "Nome", 200),
            ("destino", "Destino", 160),
            ("periodo", "Período", 180),
        )
        escolhido = sg.list_window("Viagens", "Selecione uma viagem", viagens, colunas=colunas, selecionar=True)
        if isinstance(escolhido, dict):
            return escolhido.get("id")
        return None
