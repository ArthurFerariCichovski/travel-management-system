from __future__ import annotations

import FreeSimpleGUI as sg

from tela.base import TelaBase


class TelaReserva(TelaBase):
    def menu(self) -> int:
        return sg.menu_window(
            "Hospedagens",
            ((1, "Incluir"), (2, "Alterar"), (3, "Excluir"), (4, "Listar por Viagem")),
            sair=0,
        )

    def pega_dados(
        self,
        valores: dict | None = None,
        viagem_nome: str | None = None,
        responsavel_nome: str | None = None,
    ) -> dict | None:
        valores = valores or {}
        contexto: list[str] = []
        if viagem_nome:
            contexto.append(f"Viagem selecionada: {viagem_nome}")
        if responsavel_nome:
            contexto.append(f"Responsável: {responsavel_nome}")
        if contexto:
            sg.popup("\n".join(contexto), title="Contexto da reserva")

        return sg.form_window(
            "Reserva de hospedagem",
            (
                ("local", "Local (hotel/pousada)"),
                ("cidade", "Cidade"),
                ("check_in", "Check-in (dd/mm/aaaa)"),
                ("check_out", "Check-out (dd/mm/aaaa)"),
                ("valor", "Valor (R$)"),
            ),
            valores_iniciais=valores,
        )

    def seleciona_reserva(self, reservas: list[dict]) -> dict | None:
        colunas = (
            ("viagem", "Viagem", 180),
            ("viagem_id", "Id", 80),
            ("local", "Local", 160),
            ("cidade", "Cidade", 140),
            ("check_in", "Check-in", 110),
            ("check_out", "Check-out", 110),
            ("responsavel", "Responsável", 150),
            ("valor", "Valor", 90),
        )
        return sg.list_window("Reservas", "Selecione uma reserva", reservas, colunas=colunas, selecionar=True)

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

    def seleciona_pessoa(self, pessoas: list[dict]) -> str | None:
        colunas = (
            ("nome", "Nome", 200),
            ("identificacao", "Identificação", 160),
            ("celular", "Celular", 140),
        )
        escolhido = sg.list_window("Pessoas", "Selecione uma pessoa", pessoas, colunas=colunas, selecionar=True)
        if isinstance(escolhido, dict):
            return escolhido.get("identificacao_raw") or escolhido.get("identificacao")
        return None

    def mostra_reservas(self, reservas: list[dict]) -> None:
        colunas = (
            ("viagem", "Viagem", 180),
            ("viagem_id", "Id", 80),
            ("local", "Local", 160),
            ("cidade", "Cidade", 140),
            ("check_in", "Check-in", 110),
            ("check_out", "Check-out", 110),
            ("responsavel", "Responsável", 150),
            ("valor", "Valor", 90),
        )
        sg.list_window(
            "Reservas de Hospedagem",
            "Reservas registradas",
            reservas or [{"viagem": "(vazio)"}],
            colunas=colunas,
        )
