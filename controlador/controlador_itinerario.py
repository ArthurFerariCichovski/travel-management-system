
from entidade.itinerario import ItinerarioDia
from entidade.passeio import Passeio
from tela.tela_itinerario import TelaItinerario
from controlador.controlador_viagem import ControladorViagem


class ControladorItinerario:
    def __init__(self, ctrl_viagem: ControladorViagem) -> None:
        self._tela = TelaItinerario()
        self._ctrl_viagem = ctrl_viagem
        self._dias: list[ItinerarioDia] = []

    @property
    def dias(self):
        return self._dias

    @dias.setter
    def dias(self, novos):
        self._dias = novos

    def _busca_dia(self, viagem_id: str, data_str: str):
        from entidade.pagamento import Pagamento

        data = Pagamento.parse_data(data_str)
        for dia in self._dias:
            if dia.viagem.id == viagem_id.strip() and dia.data == data:
                return dia
        return None

    def dias_incluir(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens())
        if not viagem_id:
            return
        viagem = self._ctrl_viagem._buscar_por_id(viagem_id)  # type: ignore[attr-defined]
        if not viagem:
            self._tela.erro("Viagem não encontrada.")
            return
        valores = None
        while True:
            data = self._tela.pega_data(valores)
            if not data:
                return
            try:
                if self._busca_dia(viagem.id, data):
                    raise ValueError("Dia já existente para esta viagem.")
                dia = ItinerarioDia.from_strings(viagem=viagem, data_str=data)
                self._dias.append(dia)
                self._tela.info("Dia incluído no itinerário.")
                return
            except Exception as exc:
                self._tela.erro(str(exc))
                valores = {"data": data}

    def dias_excluir(self) -> None:
        selecionado = self._tela.seleciona_dia(self._mapear_dias())
        if not isinstance(selecionado, dict):
            return
        dia = self._busca_dia(selecionado.get("viagem_id", ""), selecionado.get("data", ""))
        if not dia:
            self._tela.erro("Dia não encontrado.")
            return
        self._dias.remove(dia)
        try:
            dia.viagem.remove_dia_itinerario(dia)
        except Exception as exc:
            self._tela.erro(str(exc))
            return
        self._tela.info("Dia removido.")

    def dias_listar(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens())
        if not viagem_id:
            return
        dias = [item for item in self._mapear_dias() if item["viagem_id"] == viagem_id]
        dias.sort(key=lambda item: item["ordem"])
        for dia in dias:
            dia.pop("ordem", None)
        self._tela.mostra_dias(dias)

    def passeios_adicionar(self) -> None:
        selecionado = self._tela.seleciona_dia(self._mapear_dias())
        if not isinstance(selecionado, dict):
            return
        dia = self._busca_dia(selecionado.get("viagem_id", ""), selecionado.get("data", ""))
        if not dia:
            self._tela.erro("Dia não encontrado.")
            return
        valores = None
        while True:
            dados = self._tela.pega_dados_passeio(valores)
            if not dados:
                return
            try:
                passeio = Passeio.from_strings(
                    nome=dados["nome"],
                    local=dados["local"],
                    horario_inicio_str=dados["horario_inicio_str"],
                    horario_fim_str=dados["horario_fim_str"],
                    custo_str=dados["custo_str"],
                )
                for existente in dia.passeios:
                    if passeio.tem_sobreposicao(existente):
                        raise ValueError(
                            "Há conflito de horário com o passeio '{nome}' ({inicio} -> {fim}).".format(
                                nome=existente.nome,
                                inicio=existente.horario_inicio.strftime("%H:%M"),
                                fim=existente.horario_fim.strftime("%H:%M"),
                            )
                        )
                dia.adiciona_passeio(passeio)
                self._tela.info("Passeio adicionado ao dia.")
                return
            except Exception as exc:
                self._tela.erro(str(exc))
                valores = dados

    def passeios_remover(self) -> None:
        selecionado = self._tela.seleciona_dia(self._mapear_dias())
        if not isinstance(selecionado, dict):
            return
        dia = self._busca_dia(selecionado.get("viagem_id", ""), selecionado.get("data", ""))
        if not dia:
            self._tela.erro("Dia não encontrado.")
            return
        nome_sel = self._tela.seleciona_passeio(self._mapear_passeios(dia))
        if not isinstance(nome_sel, dict):
            return
        nome = nome_sel.get("nome", "")
        try:
            dia.remove_passeio(nome)
            self._tela.info("Passeio removido.")
        except Exception as exc:
            self._tela.erro(str(exc))

    def passeios_listar(self) -> None:
        selecionado = self._tela.seleciona_dia(self._mapear_dias())
        if not isinstance(selecionado, dict):
            return
        dia = self._busca_dia(selecionado.get("viagem_id", ""), selecionado.get("data", ""))
        if not dia:
            self._tela.erro("Dia não encontrado.")
            return
        self._tela.mostra_passeios(
            {
                "viagem": dia.viagem.nome,
                "viagem_id": dia.viagem.id,
                "data": dia.data.strftime("%d/%m/%Y"),
                "passeios": self._mapear_passeios(dia),
            }
        )

    def _mapear_dias(self) -> list[dict]:
        return [
            {
                "viagem": dia.viagem.nome,
                "viagem_id": dia.viagem.id,
                "data": dia.data.strftime("%d/%m/%Y"),
                "quantidade_passeios": len(dia.passeios),
                "ordem": dia.data,
            }
            for dia in self._dias
        ]

    def _mapear_passeios(self, dia) -> list[dict]:
        return [
            {
                "nome": passeio.nome,
                "local": passeio.local,
                "inicio": passeio.horario_inicio.strftime("%H:%M"),
                "fim": passeio.horario_fim.strftime("%H:%M"),
                "custo": f"R$ {passeio.custo:.2f}",
            }
            for passeio in dia.passeios
        ]

    def abre_tela(self) -> None:
        while True:
            op = self._tela.menu()
            if op == 0:
                break
            if op == 1:
                sub = self._tela.menu_dias()
                if sub == 1:
                    self.dias_incluir()
                elif sub == 2:
                    self.dias_excluir()
                elif sub == 3:
                    self.dias_listar()
            elif op == 2:
                sub = self._tela.menu_passeios()
                if sub == 1:
                    self.passeios_adicionar()
                elif sub == 2:
                    self.passeios_remover()
                elif sub == 3:
                    self.passeios_listar()
