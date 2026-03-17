
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime
from abc import abstractmethod
from utils.validadores import ValidadorAbstrato
from entidade.pessoa import Pessoa
from entidade.viagem import Viagem

@dataclass
class Pagamento(ValidadorAbstrato):
    data: date
    viagem: Viagem
    pessoa: Pessoa
    valor: float

    def __post_init__(self) -> None:
        if self.valor <= 0:
            raise ValueError("Valor do pagamento deve ser positivo.")
        if self.data > self.viagem.data_inicio:
            raise ValueError("Pagamento não pode ser posterior ao início da viagem.")
        if self.pessoa not in self.viagem.participantes:
            raise ValueError("Pagador não é participante da viagem.")

    @classmethod
    def parse_data(cls, data_str: str) -> date:
        try:
            return datetime.strptime(data_str.strip(), "%d/%m/%Y").date()
        except ValueError as exc:
            raise ValueError("Data inválida. Use dd/mm/aaaa.") from exc

    @abstractmethod
    def detalhes(self) -> str: ...

@dataclass
class PagamentoDinheiro(Pagamento):
    def detalhes(self) -> str:
        return "Dinheiro"

@dataclass
class PagamentoPix(Pagamento):
    cpf_pagador: str
    chave_pix: str
    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.valida_cpf(self.cpf_pagador):
            raise ValueError("CPF do pagador inválido.")
        if not self.valida_chave_pix(self.chave_pix):
            raise ValueError("Chave Pix inválida (use e-mail, celular ou CPF válido).")
    def detalhes(self) -> str:
        return f"Pix (CPF {self.cpf_pagador})"

@dataclass
class PagamentoCartao(Pagamento):
    numero: str
    bandeira: str
    parcelas: int = 1
    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.bandeira.strip():
            raise ValueError("Bandeira do cartão é obrigatória.")
        if not self.valida_cartao(self.numero):
            raise ValueError("Número de cartão inválido (Luhn 13–19 dígitos).")
        if self.parcelas < 1:
            raise ValueError("Parcelas deve ser >= 1.")
    def detalhes(self) -> str:
        return f"Cartão {self.bandeira} ({self.parcelas}x)"
