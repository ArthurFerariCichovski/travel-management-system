from __future__ import annotations

from typing import Iterable

import FreeSimpleGUI as sg
from utils.validadores import ValidadorAbstrato


class TelaBase(ValidadorAbstrato):
    """Classe base para telas com validação e leitura segura de opções."""

    def mostra_info(self, msg: str) -> None:
        sg.popup(msg, title="Informação")

    def mostra_erro(self, msg: str) -> None:
        sg.popup_error(msg, title="Erro")

    # Métodos compatíveis com controladores que já utilizavam `info`/`erro`.
    # Mantêm a assinatura enxuta e delegam para as variantes mais descritivas.
    def info(self, msg: str) -> None:  # pragma: no cover - simples encaminhamento
        self.mostra_info(msg)

    def erro(self, msg: str) -> None:  # pragma: no cover - simples encaminhamento
        self.mostra_erro(msg)

    def _ler_opcao(self, titulo: str, opcoes_validas: Iterable[int | tuple[int, str]]) -> int:
        parsed = []
        valores_validos = set()
        for opc in opcoes_validas:
            if isinstance(opc, tuple):
                valor, label = opc
            else:
                valor, label = opc, str(opc)
            if valor != 0:
                parsed.append((valor, label))
            valores_validos.add(valor)
        escolha = sg.menu_window(titulo, parsed, sair=0)
        return escolha if escolha in valores_validos else 0
