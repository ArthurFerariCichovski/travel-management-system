
from dataclasses import dataclass


@dataclass
class Empresa:
    nome: str
    cnpj: str = ""

    def __post_init__(self) -> None:
        self.nome = self.nome.strip()
        self.cnpj = self.cnpj.strip()
        if not self.nome:
            raise ValueError("Nome da empresa não pode ser vazio.")
