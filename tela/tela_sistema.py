
import FreeSimpleGUI as sg


class TelaSistema:
    def menu_principal(self) -> int:
        opcoes = [
            (1, "Pessoas"),
            (2, "Viagens"),
            (3, "Pagamentos"),
            (4, "Relatórios"),
            (5, "Transporte"),
            (6, "Itinerário"),
            (7, "Hospedagens"),
            (8, "Salvar Dados"),
            (9, "Carregar Dados"),
        ]
        return sg.menu_window("Sistema de Viagens", opcoes, sair=0)

    def pergunta_arquivo(self, padrao: str = "dados.pkl") -> str:
        nome = sg.popup_get_text(f"Informe o nome do arquivo (padrão: {padrao})", title="Arquivo")
        if nome is None:
            return ""
        return nome or padrao

    def mostra_mensagem(self, msg: str) -> None:
        sg.popup(msg, title="Informação")

    def mostra_erro(self, msg: str) -> None:
        sg.popup_error(msg, title="Erro")
