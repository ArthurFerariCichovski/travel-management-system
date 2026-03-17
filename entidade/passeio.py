
from dataclasses import dataclass
from datetime import time, datetime


@dataclass
class Passeio:
    nome: str
    local: str
    horario_inicio: time
    horario_fim: time
    custo: float = 0.0

    def __post_init__(self) -> None:
        self.nome = self.nome.strip()
        self.local = self.local.strip()
        if not self.nome:
            raise ValueError("Nome do passeio não pode ser vazio.")
        if self.custo < 0:
            raise ValueError("Custo do passeio não pode ser negativo.")
        if self.horario_fim <= self.horario_inicio:
            raise ValueError("Horário de fim deve ser posterior ao horário de início.")

    @classmethod
    def from_strings(cls, nome: str, local: str, horario_inicio_str: str, horario_fim_str: str, custo_str: str) -> "Passeio":
        try:
            hi = datetime.strptime(horario_inicio_str.strip(), "%H:%M").time()
            hf = datetime.strptime(horario_fim_str.strip(), "%H:%M").time()
        except ValueError as exc:
            raise ValueError("Horários inválidos. Use HH:MM.") from exc
        try:
            custo = float(custo_str)
        except ValueError as exc:
            raise ValueError("Custo inválido. Use um número.") from exc
        return cls(nome=nome, local=local, horario_inicio=hi, horario_fim=hf, custo=custo)

    def tem_sobreposicao(self, outro: "Passeio") -> bool:
        """Verifica se há sobreposição de horário com outro passeio"""
        return ((self.horario_inicio <= outro.horario_fim and self.horario_fim >= outro.horario_inicio) or
                (outro.horario_inicio <= self.horario_fim and outro.horario_fim >= self.horario_inicio))
