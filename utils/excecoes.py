class DadosInvalidosError(Exception):
    """Erro para dados inválidos informados pelo usuário."""

    def __init__(self, mensagem: str) -> None:
        super().__init__(mensagem)
        self.mensagem = mensagem

    def __str__(self) -> str:  # pragma: no cover - representação simples
        return self.mensagem


class RegistroNaoEncontradoError(Exception):
    """Erro para operações em registros inexistentes."""

    def __init__(self, mensagem: str) -> None:
        super().__init__(mensagem)
        self.mensagem = mensagem

    def __str__(self) -> str:  # pragma: no cover - representação simples
        return self.mensagem
