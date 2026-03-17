
from tela.tela_reserva import TelaReserva
from entidade.reserva_hospedagem import ReservaHospedagem
from controlador.controlador_viagem import ControladorViagem
from controlador.controlador_pessoa import ControladorPessoa
from utils.excecoes import DadosInvalidosError, RegistroNaoEncontradoError


class ControladorReserva:
    def __init__(self, ctrl_viagem: ControladorViagem, ctrl_pessoa: ControladorPessoa) -> None:
        self._tela = TelaReserva()
        self._ctrl_viagem = ctrl_viagem
        self._ctrl_pessoa = ctrl_pessoa
        self._reservas: list[ReservaHospedagem] = []

    @property
    def reservas(self) -> list[ReservaHospedagem]:
        return self._reservas

    @reservas.setter
    def reservas(self, novas: list[ReservaHospedagem]) -> None:
        for antiga in getattr(self, "_reservas", []):
            if antiga in antiga.viagem.reservas_hospedagem:
                antiga.viagem.remove_reserva(antiga)
        adicionadas: list[ReservaHospedagem] = []
        try:
            for reserva in novas:
                reserva.viagem.adiciona_reserva(reserva)
                adicionadas.append(reserva)
        except Exception as exc:
            for reserva in adicionadas:
                if reserva in reserva.viagem.reservas_hospedagem:
                    reserva.viagem.remove_reserva(reserva)
            raise DadosInvalidosError(f"Falha ao carregar reservas: {exc}")
        self._reservas = adicionadas

    def _busca_reservas_viagem(self, viagem_id: str) -> list[ReservaHospedagem]:
        vid = viagem_id.strip()
        return [r for r in self._reservas if r.viagem.id == vid]

    def _busca_chave(self, viagem_id: str, local: str, cidade: str):
        vid, local, cidade = viagem_id.strip(), local.strip(), cidade.strip()
        for reserva in self._reservas:
            if reserva.viagem.id == vid and reserva.local == local and reserva.cidade == cidade:
                return reserva
        return None

    def incluir(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens())
        if not viagem_id:
            return
        responsavel_id = self._tela.seleciona_pessoa(self._resumo_pessoas())
        if not responsavel_id:
            return
        try:
            viagem = self._ctrl_viagem._buscar_por_id(viagem_id)  # type: ignore[attr-defined]
            if not viagem:
                raise RegistroNaoEncontradoError("Viagem não encontrada.")
            responsavel = self._ctrl_pessoa._buscar_por_identificacao(responsavel_id)  # type: ignore[attr-defined]
            if not responsavel:
                raise RegistroNaoEncontradoError("Pessoa responsável não encontrada.")
        except (DadosInvalidosError, RegistroNaoEncontradoError) as exc:
            self._tela.mostra_erro(str(exc))
            return
        except Exception as exc:
            self._tela.mostra_erro(f"Erro inesperado: {exc}")
            return

        valores = None
        while True:
            dados = self._tela.pega_dados(valores=valores, viagem_nome=viagem.nome, responsavel_nome=responsavel.nome)
            if not dados:
                return
            try:
                reserva = ReservaHospedagem.from_strings(
                    viagem=viagem,
                    responsavel=responsavel,
                    local=dados["local"],
                    cidade=dados["cidade"],
                    check_in_str=dados["check_in"],
                    check_out_str=dados["check_out"],
                    valor_str=dados["valor"],
                )
                if self._busca_chave(viagem.id, reserva.local, reserva.cidade):
                    viagem.remove_reserva(reserva)
                    raise DadosInvalidosError("Já existe uma reserva para esse local/cidade nesta viagem.")
                viagem.adiciona_reserva(reserva)
                self._reservas.append(reserva)
                self._tela.mostra_info("Reserva incluída.")
                return
            except ValueError as exc:
                self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                valores = dados
            except (DadosInvalidosError, RegistroNaoEncontradoError) as exc:
                self._tela.mostra_erro(str(exc))
                valores = dados
            except Exception as exc:
                self._tela.mostra_erro(f"Erro inesperado: {exc}")
                valores = dados

    def alterar(self) -> None:
        selecionada = self._tela.seleciona_reserva(self._mapear_reservas())
        if not isinstance(selecionada, dict):
            return
        alvo = self._busca_chave(selecionada.get("viagem_id", ""), selecionada.get("local", ""), selecionada.get("cidade", ""))
        if not alvo:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Reserva não encontrada.")))
            return
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens()) or selecionada.get("viagem_id", "")
        responsavel_id = self._tela.seleciona_pessoa(self._resumo_pessoas()) or selecionada.get("responsavel_ident", "")
        try:
            viagem = self._ctrl_viagem._buscar_por_id(viagem_id)  # type: ignore[attr-defined]
            if not viagem:
                raise RegistroNaoEncontradoError("Viagem não encontrada.")
            responsavel = self._ctrl_pessoa._buscar_por_identificacao(responsavel_id)  # type: ignore[attr-defined]
            if not responsavel:
                raise RegistroNaoEncontradoError("Pessoa responsável não encontrada.")
        except (DadosInvalidosError, RegistroNaoEncontradoError) as exc:
            self._tela.mostra_erro(str(exc))
            return
        except Exception as exc:
            self._tela.mostra_erro(f"Erro inesperado: {exc}")
            return

        valores = selecionada
        while True:
            dados = self._tela.pega_dados(
                valores=valores,
                viagem_nome=viagem.nome,
                responsavel_nome=responsavel.nome,
            )
            if not dados:
                return
            try:
                nova = ReservaHospedagem.from_strings(
                    viagem=viagem,
                    responsavel=responsavel,
                    local=dados["local"],
                    cidade=dados["cidade"],
                    check_in_str=dados["check_in"],
                    check_out_str=dados["check_out"],
                    valor_str=dados["valor"],
                )
                chave_nova = (nova.viagem.id, nova.local, nova.cidade)
                for reserva in self._reservas:
                    if reserva is alvo:
                        continue
                    if (reserva.viagem.id, reserva.local, reserva.cidade) == chave_nova:
                        nova.viagem.remove_reserva(nova)
                        raise DadosInvalidosError("Já existe reserva com essa nova combinação.")
                origem = alvo.viagem
                if alvo in origem.reservas_hospedagem:
                    origem.remove_reserva(alvo)
                try:
                    nova.viagem.adiciona_reserva(nova)
                except Exception as exc:
                    origem.adiciona_reserva(alvo)
                    if nova in nova.viagem.reservas_hospedagem:
                        nova.viagem.remove_reserva(nova)
                    raise DadosInvalidosError(f"Falha ao atualizar reserva: {exc}")
                idx = self._reservas.index(alvo)
                self._reservas[idx] = nova
                self._tela.mostra_info("Reserva alterada.")
                return
            except ValueError as exc:
                self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                valores = dados
            except (DadosInvalidosError, RegistroNaoEncontradoError) as exc:
                self._tela.mostra_erro(str(exc))
                valores = dados
            except Exception as exc:
                self._tela.mostra_erro(f"Erro inesperado: {exc}")
                valores = dados

    def excluir(self) -> None:
        selecionada = self._tela.seleciona_reserva(self._mapear_reservas())
        if not isinstance(selecionada, dict):
            return
        alvo = self._busca_chave(selecionada.get("viagem_id", ""), selecionada.get("local", ""), selecionada.get("cidade", ""))
        if not alvo:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Reserva não encontrada.")))
            return
        if alvo in alvo.viagem.reservas_hospedagem:
            alvo.viagem.remove_reserva(alvo)
        self._reservas.remove(alvo)
        self._tela.mostra_info("Reserva excluída.")

    def listar_por_viagem(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens())
        if not viagem_id:
            return
        self._tela.mostra_reservas([
            r for r in self._mapear_reservas() if r["viagem_id"] == viagem_id
        ])

    def abre_tela(self) -> None:
        ops = {1: self.incluir, 2: self.alterar, 3: self.excluir, 4: self.listar_por_viagem}
        while True:
            op = self._tela.menu()
            if op == 0:
                break
            ops[op]()

    def _mapear_reservas(self) -> list[dict]:
        return [
            {
                "viagem": reserva.viagem.nome,
                "viagem_id": reserva.viagem.id,
                "local": reserva.local,
                "cidade": reserva.cidade,
                "check_in": reserva.check_in.strftime("%d/%m/%Y"),
                "check_out": reserva.check_out.strftime("%d/%m/%Y"),
                "responsavel": reserva.responsavel.nome,
                "valor": f"R$ {reserva.valor:.2f}",
                "responsavel_ident": reserva.responsavel.identificacao,
            }
            for reserva in self._reservas
        ]

    def _resumo_pessoas(self) -> list[dict]:
        return [
            {
                "nome": p.nome,
                "identificacao": p.formatar_identificacao_amigavel(),
                "identificacao_raw": p.identificacao,
                "celular": p.formatar_celular_amigavel(),
            }
            for p in self._ctrl_pessoa.pessoas
        ]
