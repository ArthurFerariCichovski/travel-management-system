
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import List
from entidade.passeio import Passeio
from entidade.viagem import Viagem


@dataclass
class ItinerarioDia:
    viagem: Viagem
    data: date
    passeios: List[Passeio] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not (self.viagem.data_inicio <= self.data <= self.viagem.data_fim):
            raise ValueError("Data do dia do itinerário fora do período da viagem.")
        self.viagem._registrar_dia(self)

    @classmethod
    def from_strings(cls, viagem: Viagem, data_str: str) -> "ItinerarioDia":
        try:
            d = datetime.strptime(data_str.strip(), "%d/%m/%Y").date()
        except ValueError as exc:
            raise ValueError("Data inválida. Use dd/mm/aaaa.") from exc
        return cls(viagem=viagem, data=d)

    def adiciona_passeio(self, passeio: Passeio) -> None:
        self.viagem._registrar_passeio(self, passeio)

    def remove_passeio(self, nome: str) -> None:
        nome = nome.strip()
        alvo = next((x for x in self.passeios if x.nome == nome), None)
        if not alvo:
            raise ValueError("Passeio não encontrado neste dia.")
        self.passeios.remove(alvo)
