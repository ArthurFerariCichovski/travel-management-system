
import FreeSimpleGUI as sg


class TelaPessoa:
    def menu(self) -> int:
        opcoes = [
            (1, "Incluir"),
            (2, "Alterar"),
            (3, "Excluir"),
            (4, "Listar"),
        ]
        return sg.menu_window("Pessoas", opcoes, sair=0)

    def pega_dados(self, valores: dict | None = None) -> dict | None:
        dados = sg.form_window(
            "Cadastro/Atualização de Pessoa",
            [
                ("nome", "Nome"),
                ("celular", "Celular"),
                ("identificacao", "CPF/Passaporte"),
                ("data_nascimento_str", "Data de nascimento (dd/mm/aaaa)"),
            ],
            valores_iniciais=valores,
        )
        return dados

    def pega_identificacao(self) -> str | None:
        return sg.popup_get_text("Informe a identificação (CPF/Passaporte):", title="Identificação") or ""

    def mostra_pessoas(self, pessoas: list[dict]) -> None:
        colunas = [
            ("nome", "Nome", 200),
            ("identificacao", "Identificação", 150),
            ("data_nascimento", "Nascimento", 110),
            ("celular", "Celular", 130),
        ]
        sg.list_window("Pessoas cadastradas", "Lista de pessoas", pessoas or [{"nome": "(nenhum registro)"}], colunas=colunas)

    def seleciona_pessoa(self, pessoas: list[dict]) -> str | None:
        colunas = [
            ("nome", "Nome", 200),
            ("identificacao", "Identificação", 150),
            ("data_nascimento", "Nascimento", 110),
            ("celular", "Celular", 130),
        ]
        escolhido = sg.list_window(
            "Escolher pessoa",
            "Selecione uma pessoa",
            pessoas,
            colunas=colunas,
            selecionar=True,
        )
        if isinstance(escolhido, dict):
            return escolhido.get("identificacao_raw") or escolhido.get("identificacao")
        return None

    def mostra_mensagem(self, msg: str) -> None:
        sg.popup(msg, title="Informação")

    def mostra_erro(self, msg: str) -> None:
        sg.popup_error(msg, title="Erro")
