
from __future__ import annotations

import FreeSimpleGUI as sg
from tela.base import TelaBase


class TelaViagem(TelaBase):
    def menu(self) -> int:
        return self._ler_opcao(
            "Viagens",
            (
                (1, "Incluir"),
                (2, "Alterar"),
                (3, "Excluir"),
                (4, "Listar"),
                (5, "Gerenciar participantes"),
                0,
            ),
        )

    def pega_dados(self, valores: dict | None = None) -> dict | None:
        return sg.form_window(
            "Cadastro/Atualização de Viagem",
            [
                ("nome", "Nome da viagem"),
                ("data_inicio_str", "Data início (dd/mm/aaaa)"),
                ("data_fim_str", "Data fim (dd/mm/aaaa)"),
                ("destino_principal", "Destino principal"),
                ("valor_base_str", "Valor base (R$)"),
            ],
            valores_iniciais=valores,
        )

    def pega_id(self) -> str:
        return sg.popup_get_text("Informe o id da viagem:", title="Viagem") or ""

    def seleciona_viagem(self, viagens: list[dict]) -> str | None:
        colunas = [
            ("id", "ID", 80),
            ("nome", "Nome", 200),
            ("destino", "Destino", 160),
            ("periodo", "Período", 160),
            ("valor_base", "Valor base", 110),
            ("preco_total", "Preço total", 110),
            ("participantes", "Participantes", 110),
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
            ("nome", "Nome", 200),
            ("identificacao", "Identificação", 150),
            ("celular", "Celular", 130),
        ]
        escolhido = sg.list_window(
            "Escolher pessoa",
            "Selecione uma pessoa",
            pessoas,
            colunas=colunas,
            selecionar=True,
        )
        if isinstance(escolhido, dict):
            return escolhido.get("identificacao_raw") or escolhido.get("identificacao")
        return None

    def seleciona_participante(self, participantes: list[dict]) -> str | None:
        colunas = [
            ("nome", "Nome", 220),
            ("identificacao", "Identificação", 150),
            ("celular", "Celular", 130),
        ]
        escolhido = sg.list_window(
            "Escolher participante",
            "Selecione um participante",
            participantes,
            colunas=colunas,
            selecionar=True,
        )
        if isinstance(escolhido, dict):
            return escolhido.get("identificacao_raw") or escolhido.get("identificacao")
        return None

    def mostra_viagens(self, viagens: list[dict]):
        colunas = [
            ("id", "ID", 80),
            ("nome", "Nome", 200),
            ("destino", "Destino", 160),
            ("periodo", "Período", 160),
            ("valor_base", "Valor base", 110),
            ("preco_total", "Preço total", 110),
            ("participantes", "Participantes", 110),
        ]
        sg.list_window("Viagens", "Viagens cadastradas", viagens or [{"nome": "(nenhuma viagem)"}], colunas=colunas)

    def menu_participantes(self) -> int:
        return self._ler_opcao(
            "Participantes da Viagem",
            ((1, "Adicionar"), (2, "Remover"), (3, "Listar"), 0),
        )

    def mostra_participantes(self, dados_viagem: dict):
        participantes = dados_viagem.get("participantes", [])
        colunas = [("nome", "Nome", 220), ("identificacao", "Identificação", 200)]
        sg.list_window(
            "Participantes",
            f"Participantes de {dados_viagem['nome']}",
            participantes or [{"nome": "(sem participantes)"}],
            colunas=colunas,
        )

    def pega_identificacao_participante(self, prompt: str) -> str:
        return sg.popup_get_text(prompt, title="Participante") or ""
