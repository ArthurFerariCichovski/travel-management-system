
from __future__ import annotations

import FreeSimpleGUI as sg
from tela.base import TelaBase


class TelaPagamento(TelaBase):
    def menu(self) -> int:
        return self._ler_opcao(
            "Pagamentos",
            (
                (1, "Incluir"),
                (2, "Excluir"),
                (3, "Listar por Viagem"),
                (4, "Saldo por Pessoa"),
                (5, "Verificar status da viagem"),
                0,
            ),
        )

    def pega_data_valor(self, valores_iniciais: dict | None = None) -> dict | None:
        return sg.form_window(
            "Dados do pagamento",
            [
                ("data", "Data (dd/mm/aaaa)"),
                ("valor", "Valor (R$)"),
            ],
            valores_iniciais=valores_iniciais,
        )

    def escolhe_modalidade(self) -> str:
        modalidades = [
            {"codigo": "dinheiro", "descricao": "Dinheiro"},
            {"codigo": "pix", "descricao": "Pix"},
            {"codigo": "cartao", "descricao": "Cartão"},
        ]
        escolhido = sg.list_window(
            "Modalidade",
            "Selecione a forma de pagamento",
            modalidades,
            colunas=[("descricao", "Modalidade", 220)],
            selecionar=True,
        )
        if isinstance(escolhido, dict):
            return escolhido.get("codigo", "")
        return ""

    def pega_pix(self, valores: dict | None = None) -> dict | None:
        return (
            sg.form_window(
                "Dados Pix",
                [("cpf_pagador", "CPF do pagador"), ("chave_pix", "Chave Pix")],
                valores_iniciais=valores,
            )
            or {}
        )

    def pega_cartao(self, valores: dict | None = None) -> dict | None:
        dados = sg.form_window(
            "Dados do cartão",
            [("numero", "Número"), ("bandeira", "Bandeira"), ("parcelas", "Parcelas (>=1)")],
            valores_iniciais=valores,
        )
        if dados and dados.get("parcelas"):
            try:
                dados["parcelas"] = int(dados["parcelas"])
            except Exception:
                dados["parcelas"] = 1
        return dados or {}

    def pega_id_viagem(self) -> str:
        return sg.popup_get_text("Id da viagem:", title="Pagamento") or ""

    def pega_identificacao(self) -> str:
        return sg.popup_get_text("Identificação da pessoa:", title="Pagamento") or ""

    def mostra_pagamentos(self, pagamentos: list[dict]):
        colunas = [
            ("pessoa", "Pessoa", 180),
            ("viagem", "Viagem", 170),
            ("viagem_id", "ID Viagem", 90),
            ("data", "Data", 100),
            ("valor_formatado", "Valor", 100),
            ("detalhes", "Detalhes", 240),
        ]
        sg.list_window(
            "Pagamentos",
            "Registros de pagamento",
            pagamentos or [{"pessoa": "(nenhum pagamento)"}],
            colunas=colunas,
        )

    def seleciona_pagamento(self, pagamentos: list[dict]) -> dict | None:
        colunas = [
            ("pessoa", "Pessoa", 180),
            ("viagem", "Viagem", 170),
            ("viagem_id", "ID Viagem", 90),
            ("data", "Data", 100),
            ("valor_formatado", "Valor", 100),
            ("detalhes", "Detalhes", 240),
        ]
        escolhido = sg.list_window(
            "Escolher pagamento",
            "Selecione um pagamento",
            pagamentos,
            colunas=colunas,
            selecionar=True,
        )
        return escolhido if isinstance(escolhido, dict) else None

    def seleciona_viagem(self, viagens: list[dict]) -> str | None:
        colunas = [
            ("id", "ID", 80),
            ("nome", "Nome", 220),
            ("destino", "Destino", 150),
            ("periodo", "Período", 160),
        ]
        escolhido = sg.list_window(
            "Escolher viagem",
            "Selecione uma viagem",
            viagens,
            colunas=colunas,
            selecionar=True,
        )
        if isinstance(escolhido, dict):
            return escolhido.get("id")
        return None

    def seleciona_pessoa(self, pessoas: list[dict]) -> str | None:
        colunas = [
            ("nome", "Nome", 220),
            ("identificacao", "Identificação", 150),
            ("celular", "Celular", 130),
        ]
        escolhido = sg.list_window(
            "Escolher pagador",
            "Selecione uma pessoa",
            pessoas,
            colunas=colunas,
            selecionar=True,
        )
        if isinstance(escolhido, dict):
            return escolhido.get("identificacao_raw") or escolhido.get("identificacao")
        return None

