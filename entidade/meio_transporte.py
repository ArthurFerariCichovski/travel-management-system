
from dataclasses import dataclass


@dataclass
class MeioTransporte:
    codigo: str
    descricao: str

    def __post_init__(self) -> None:
        self.codigo = self.codigo.strip().upper()
        self.descricao = self.descricao.strip()
        if not self.codigo:
            raise ValueError("Código do meio de transporte não pode ser vazio.")
        if not self.descricao:
            raise ValueError("Descrição do meio de transporte não pode ser vazia.")
