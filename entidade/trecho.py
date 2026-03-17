
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime
from entidade.empresa import Empresa
from entidade.meio_transporte import MeioTransporte


@dataclass
class Trecho:
    codigo: str
    origem: str
    destino: str
    data: date
    preco: float
    empresa: Empresa
    meio: MeioTransporte

    def __post_init__(self) -> None:
        self.codigo = self.codigo.strip().upper()
        self.origem = self.origem.strip()
        self.destino = self.destino.strip()
        if not self.codigo:
            raise ValueError("Código do trecho não pode ser vazio.")
        if not self.origem or not self.destino:
            raise ValueError("Origem e destino são obrigatórios.")
        if self.preco < 0:
            raise ValueError("Preço do trecho não pode ser negativo.")

    @classmethod
    def from_strings(
        cls,
        codigo: str,
        origem: str,
        destino: str,
        data_str: str,
        preco_str: str,
        empresa: Empresa,
        meio: MeioTransporte,
    ) -> "Trecho":
        try:
            dt = datetime.strptime(data_str.strip(), "%d/%m/%Y").date()
        except ValueError as exc:
            raise ValueError("Data inválida. Use dd/mm/aaaa.") from exc
        try:
            preco = float(preco_str.replace(",", "."))
        except Exception as exc:
            raise ValueError("Preço inválido.") from exc
        return cls(codigo=codigo, origem=origem, destino=destino, data=dt, preco=preco, empresa=empresa, meio=meio)
