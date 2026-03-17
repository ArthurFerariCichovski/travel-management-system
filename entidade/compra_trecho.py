
from __future__ import annotations
from dataclasses import dataclass
from entidade.viagem import Viagem
from entidade.trecho import Trecho


@dataclass
class CompraTrecho:
    viagem: Viagem
    trecho: Trecho
    quantidade: int

    def __post_init__(self) -> None:
        if self.quantidade < 1:
            raise ValueError("Quantidade deve ser >= 1.")
        if not (self.viagem.data_inicio <= self.trecho.data <= self.viagem.data_fim):
            raise ValueError("Data do trecho fora do período da viagem.")
        self.viagem._registrar_compra_trecho(self)
