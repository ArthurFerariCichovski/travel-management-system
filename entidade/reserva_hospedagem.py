
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime
from entidade.viagem import Viagem
from entidade.pessoa import Pessoa


@dataclass
class ReservaHospedagem:
    viagem: Viagem
    responsavel: Pessoa
    local: str
    cidade: str
    check_in: date
    check_out: date
    valor: float

    def __post_init__(self) -> None:
        self.local = self.local.strip()
        self.cidade = self.cidade.strip()
        if not self.local:
            raise ValueError("Local da hospedagem não pode ser vazio.")
        if self.valor < 0:
            raise ValueError("Valor não pode ser negativo.")
        if self.check_out < self.check_in:
            raise ValueError("Check-out não pode ser anterior ao check-in.")
        if not (self.viagem.data_inicio <= self.check_in <= self.viagem.data_fim):
            raise ValueError("Check-in fora do período da viagem.")
        if not (self.viagem.data_inicio <= self.check_out <= self.viagem.data_fim):
            raise ValueError("Check-out fora do período da viagem.")
        if self.responsavel not in self.viagem.participantes:
            raise ValueError("Responsável não é participante desta viagem.")
        self.viagem._registrar_reserva(self, validar_periodo=True)

    @classmethod
    def from_strings(
        cls,
        viagem: Viagem,
        responsavel: Pessoa,
        local: str,
        cidade: str,
        check_in_str: str,
        check_out_str: str,
        valor_str: str,
    ) -> "ReservaHospedagem":
        try:
            ci = datetime.strptime(check_in_str.strip(), "%d/%m/%Y").date()
            co = datetime.strptime(check_out_str.strip(), "%d/%m/%Y").date()
        except ValueError as exc:
            raise ValueError("Datas inválidas. Use dd/mm/aaaa.") from exc
        try:
            valor = float(valor_str.replace(",", "."))
        except Exception as exc:
            raise ValueError("Valor inválido.") from exc
        return cls(
            viagem=viagem,
            responsavel=responsavel,
            local=local,
            cidade=cidade,
            check_in=ci,
            check_out=co,
            valor=valor,
        )
