
from __future__ import annotations

import FreeSimpleGUI as sg


class TelaRelatorios:
    def menu(self) -> int:
        opcoes = [
            (1, "Destinos mais populares"),
            (2, "Viagens mais caras e mais baratas"),
            (3, "Passeios mais populares"),
            (4, "Passeios mais caros e mais baratos"),
            (5, "Custos de hospedagem por viagem"),
        ]
        return sg.menu_window("Relatórios", opcoes, sair=0)

    def mostra_lista(
        self,
        titulo: str,
        linhas: list[dict],
        colunas: list[tuple[str, str, int | None]],
    ) -> None:
        linhas = linhas or [{colunas[0][0]: "(vazio)"}]
        sg.list_window(titulo, "Resultados", linhas, colunas=colunas)

    def mostra_erro(self, msg: str) -> None:
        sg.popup_error(msg, title="Erro")
