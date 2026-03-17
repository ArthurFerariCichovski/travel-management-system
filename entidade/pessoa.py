from __future__ import annotations
from datetime import date, datetime
from utils.validadores import ValidadorAbstrato

class Pessoa(ValidadorAbstrato):
    """Entidade que representa uma pessoa cadastrada no sistema."""

    def __init__(self, nome: str, celular: str, identificacao: str, data_nascimento: date) -> None:
        self._nome: str
        self._celular: str
        self._identificacao: str
        self._data_nascimento: date

        # Use the property setters to concentrar a validação e normalização dos dados
        self.nome = nome
        self.celular = celular
        self.identificacao = identificacao
        self.data_nascimento = data_nascimento

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, value: str) -> None:
        valor_normalizado = str(value).strip()
        if not valor_normalizado:
            raise ValueError("Nome não pode ser vazio.")
        self._nome = valor_normalizado

    @property
    def celular(self) -> str:
        return self._celular

    @celular.setter
    def celular(self, value: str) -> None:
        valor_normalizado = self._formatar_celular_canonico(str(value).strip())
        if not self.valida_celular(valor_normalizado):
            raise ValueError("Celular inválido. Use 9 a 11 dígitos.")
        self._celular = valor_normalizado

    @property
    def identificacao(self) -> str:
        return self._identificacao

    @identificacao.setter
    def identificacao(self, value: str) -> None:
        valor_normalizado = self._formatar_identificacao_canonico(str(value).strip())
        if not valor_normalizado:
            raise ValueError("Identificação (CPF/Passaporte) não pode ser vazia.")
        if not (self.valida_cpf(valor_normalizado) or self.valida_passaporte(valor_normalizado)):
            raise ValueError(
                "Identificação inválida. Informe CPF válido ou Passaporte no formato 2 letras + 6–9 chars."
            )
        self._identificacao = valor_normalizado

    @property
    def data_nascimento(self) -> date:
        return self._data_nascimento

    @data_nascimento.setter
    def data_nascimento(self, value: date) -> None:
        if not isinstance(value, date):
            raise ValueError("data_nascimento deve ser datetime.date")
        if not self._maior_de_idade(value):
            raise ValueError("Apenas maiores de 18 anos podem ser cadastrados.")
        self._data_nascimento = value

    def maior_de_idade(self, hoje: date | None = None) -> bool:
        return self._maior_de_idade(self.data_nascimento, hoje)

    @classmethod
    def from_strings(cls, nome: str, celular: str, identificacao: str, data_nascimento_str: str) -> "Pessoa":
        try:
            dn = datetime.strptime(data_nascimento_str.strip(), "%d/%m/%Y").date()
        except ValueError as exc:
            raise ValueError("Data de nascimento inválida. Use dd/mm/aaaa.") from exc
        return cls(nome=nome, celular=celular, identificacao=identificacao, data_nascimento=dn)

    def _formatar_celular_canonico(self, celular: str) -> str:
        """Converte celular para formato canônico (apenas dígitos)"""
        return self.somente_digitos(celular)

    def _formatar_identificacao_canonico(self, identificacao: str) -> str:
        """Converte identificação para formato canônico (apenas dígitos para CPF, original para passaporte)"""
        somente_digitos = self.somente_digitos(identificacao)
        if self.valida_cpf(somente_digitos):
            return somente_digitos
        return identificacao  # passaporte mantém formato original

    def _maior_de_idade(self, nascimento: date, hoje: date | None = None) -> bool:
        hoje = hoje or date.today()
        idade = hoje.year - nascimento.year - ((hoje.month, hoje.day) < (nascimento.month, nascimento.day))
        return idade >= 18

    def formatar_celular_amigavel(self) -> str:
        """Retorna celular em formato amigável (XX) XXXXX-XXXX"""
        cel = self.celular
        if len(cel) == 11:
            return f"({cel[0:2]}) {cel[2:7]}-{cel[7:]}"
        elif len(cel) == 10:
            return f"({cel[0:2]}) {cel[2:6]}-{cel[6:]}"
        return cel  # retorna original se não conseguir formatar

    def formatar_identificacao_amigavel(self) -> str:
        """Retorna identificação em formato amigável (XXX.XXX.XXX-XX para CPF)"""
        if self.valida_cpf(self.identificacao):
            cpf = self.identificacao
            return f"{cpf[0:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
        return self.identificacao  # retorna passaporte no formato original
