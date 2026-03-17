
from tela.tela_sistema import TelaSistema
from controlador.controlador_pessoa import ControladorPessoa
from controlador.controlador_viagem import ControladorViagem
from controlador.controlador_pagamento import ControladorPagamento
from controlador.controlador_transporte import ControladorTransporte
from controlador.controlador_itinerario import ControladorItinerario
from controlador.controlador_reserva import ControladorReserva
from controlador.controlador_relatorios import ControladorRelatorios
from persistencia.datastore import DataStore


class ControladorSistema:
    def __init__(self) -> None:
        self._tela = TelaSistema()
        self._ctrl_pessoa = ControladorPessoa()
        self._ctrl_viagem = ControladorViagem(self._ctrl_pessoa)
        self._ctrl_pagamento = ControladorPagamento(self._ctrl_pessoa, self._ctrl_viagem)
        self._ctrl_transporte = ControladorTransporte(self._ctrl_viagem)
        self._ctrl_itinerario = ControladorItinerario(self._ctrl_viagem)
        self._ctrl_reserva = ControladorReserva(self._ctrl_viagem, self._ctrl_pessoa)
        self._ctrl_relatorios = ControladorRelatorios(self._ctrl_viagem, self._ctrl_itinerario, self._ctrl_reserva)
        self._store = DataStore(
            self._ctrl_pessoa, self._ctrl_viagem, self._ctrl_pagamento,
            self._ctrl_transporte, self._ctrl_itinerario, self._ctrl_reserva
        )

    def inicia(self) -> None:
        while True:
            opc = self._tela.menu_principal()
            if opc == 0:
                self._tela.mostra_mensagem("Encerrando... Até logo!"); break
            if opc == 1:
                self._ctrl_pessoa.abre_tela()
            elif opc == 2:
                self._ctrl_viagem.abre_tela()
            elif opc == 3:
                self._ctrl_pagamento.abre_tela()
            elif opc == 4:
                self._ctrl_relatorios.abre_tela()
            elif opc == 5:
                self._ctrl_transporte.abre_tela()
            elif opc == 6:
                self._ctrl_itinerario.abre_tela()
            elif opc == 7:
                self._ctrl_reserva.abre_tela()
            elif opc == 8:
                path = self._tela.pergunta_arquivo("dados.pkl")
                if not path:
                    self._tela.mostra_mensagem("Operação cancelada."); continue
                try:
                    self._store.save(path); self._tela.mostra_mensagem(f"Dados salvos em '{path}'.")
                except Exception as exc:
                    self._tela.mostra_erro(str(exc))
            elif opc == 9:
                path = self._tela.pergunta_arquivo("dados.pkl")
                if not path:
                    self._tela.mostra_mensagem("Operação cancelada."); continue
                try:
                    self._store.load(path); self._tela.mostra_mensagem(f"Dados carregados de '{path}'.")
                except FileNotFoundError:
                    self._tela.mostra_erro("Arquivo não encontrado.")
                except Exception as exc:
                    self._tela.mostra_erro(str(exc))
            else:
                self._tela.mostra_erro("Opção inválida.")
