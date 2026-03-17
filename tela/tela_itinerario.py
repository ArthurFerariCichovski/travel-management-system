
from __future__ import annotations

import FreeSimpleGUI as sg

from tela.base import TelaBase


class TelaItinerario(TelaBase):
    def menu(self) -> int:
        return sg.menu_window(
            "Itinerário",
            ((1, "Dias"), (2, "Passeios (em um dia)")),
            sair=0,
        )

    def menu_dias(self) -> int:
        return sg.menu_window(
            "Dias do Itinerário",
            ((1, "Incluir dia"), (2, "Excluir dia"), (3, "Listar dias de uma viagem")),
            sair=0,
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

    def pega_data(self, valores: dict | None = None) -> str | None:
        dados = sg.form_window("Data do dia", (("data", "Data (dd/mm/aaaa)"),), valores_iniciais=valores)
        if not dados:
            return None
        return dados.get("data", "")

    def mostra_dias(self, dias: list[dict]) -> None:
        colunas = (
            ("data", "Data", 120),
            ("viagem", "Viagem", 200),
            ("viagem_id", "ID Viagem", 90),
            ("quantidade_passeios", "Passeios", 100),
        )
        sg.list_window("Dias cadastrados", "Dias da viagem", dias or [{"data": "(vazio)"}], colunas=colunas)

    def menu_passeios(self) -> int:
        return sg.menu_window(
            "Passeios do Dia",
            ((1, "Adicionar passeio"), (2, "Remover passeio"), (3, "Listar passeios do dia")),
            sair=0,
        )

    def pega_dados_passeio(self, valores: dict | None = None) -> dict | None:
        return sg.form_window(
            "Passeio",
            (
                ("nome", "Nome"),
                ("local", "Local"),
                ("horario_inicio_str", "Horário de início (HH:MM)"),
                ("horario_fim_str", "Horário de fim (HH:MM)"),
                ("custo_str", "Custo (R$)"),
            ),
            valores_iniciais=valores,
        )

    def mostra_passeios(self, dados_dia: dict) -> None:
        colunas = (
            ("nome", "Passeio", 200),
            ("local", "Local", 180),
            ("inicio", "Início", 90),
            ("fim", "Fim", 90),
            ("custo", "Custo", 90),
        )
        sg.list_window(
            f"Passeios – {dados_dia['data']} ({dados_dia['viagem']})",
            "Passeios do dia",
            dados_dia.get("passeios") or [{"nome": "(vazio)"}],
            colunas=colunas,
        )

    def seleciona_dia(self, dias: list[dict]) -> dict | None:
        colunas = (
            ("data", "Data", 120),
            ("viagem", "Viagem", 200),
            ("viagem_id", "ID Viagem", 90),
            ("quantidade_passeios", "Passeios", 100),
        )
        return sg.list_window("Dias do itinerário", "Selecione um dia", dias, colunas=colunas, selecionar=True)

    def seleciona_passeio(self, passeios: list[dict]) -> dict | None:
        colunas = (
            ("nome", "Passeio", 200),
            ("local", "Local", 180),
            ("inicio", "Início", 90),
            ("fim", "Fim", 90),
            ("custo", "Custo", 90),
        )
        return sg.list_window("Passeios", "Selecione um passeio", passeios, colunas=colunas, selecionar=True)

    def info(self, msg: str) -> None:
        self.mostra_info(msg)

    def erro(self, msg: str) -> None:
        self.mostra_erro(msg)
