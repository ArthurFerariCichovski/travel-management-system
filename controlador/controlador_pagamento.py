
from tela.tela_pagamento import TelaPagamento
from controlador.controlador_pessoa import ControladorPessoa
from controlador.controlador_viagem import ControladorViagem
from entidade.pagamento import Pagamento, PagamentoDinheiro, PagamentoPix, PagamentoCartao
from utils.excecoes import DadosInvalidosError, RegistroNaoEncontradoError


class ControladorPagamento:
    def __init__(self, ctrl_pessoa: ControladorPessoa, ctrl_viagem: ControladorViagem) -> None:
        self._pagamentos: list[Pagamento] = []
        self._tela = TelaPagamento()
        self._ctrl_pessoa = ctrl_pessoa
        self._ctrl_viagem = ctrl_viagem

    def _por_viagem(self, viagem_id: str):
        vid = viagem_id.strip()
        return [p for p in self._pagamentos if p.viagem.id == vid]

    def incluir(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens())
        if not viagem_id:
            viagem_id = self._tela.pega_id_viagem().strip()
        if not viagem_id:
            self._tela.mostra_erro("Viagem não selecionada.")
            return

        ident_pagador = self._tela.seleciona_pessoa(self._resumo_pessoas())
        if not ident_pagador:
            ident_pagador = self._tela.pega_identificacao().strip()
        if not ident_pagador:
            self._tela.mostra_erro("Pagador não selecionado.")
            return

        v = self._ctrl_viagem._buscar_por_id(viagem_id)  # type: ignore[attr-defined]
        if not v:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Viagem não encontrada.")))
            return
        p = self._ctrl_pessoa._buscar_por_identificacao(ident_pagador)  # type: ignore
        if not p:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Pessoa não encontrada.")))
            return

        valores_base = None
        while True:
            dados = self._tela.pega_data_valor(valores_iniciais=valores_base)
            if not dados:
                return
            try:
                data = Pagamento.parse_data(dados["data"])
                valor = float(dados["valor"].replace(",", "."))
                total_pago = sum(pg.valor for pg in self._pagamentos if pg.viagem == v)
                limite_disponivel = v.preco_total - total_pago
                if limite_disponivel <= 0:
                    self._tela.mostra_erro(
                        "Valor total da viagem já foi quitado; não é possível registrar novos pagamentos."
                    )
                    valores_base = dados
                    continue
                if valor > limite_disponivel:
                    self._tela.mostra_erro(
                        f"Pagamento excede o valor total da viagem. Disponível: R$ {limite_disponivel:.2f}."
                    )
                    valores_base = dados
                    continue

                obj = None
                mod = self._tela.escolhe_modalidade()
                if mod == "dinheiro":
                    obj = PagamentoDinheiro(data=data, viagem=v, pessoa=p, valor=valor)
                elif mod == "pix":
                    extras = None
                    while True:
                        extra = self._tela.pega_pix(extras)
                        if not extra:
                            extras = None
                            break
                        try:
                            obj = PagamentoPix(data=data, viagem=v, pessoa=p, valor=valor, **extra)
                            break
                        except ValueError as exc:
                            self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                            extras = extra
                        except Exception as exc:
                            self._tela.mostra_erro(f"Erro inesperado: {exc}")
                            extras = extra
                    if extras is None and obj is None:
                        valores_base = dados
                        continue
                elif mod == "cartao":
                    extras = None
                    while True:
                        extra = self._tela.pega_cartao(extras)
                        if not extra:
                            extras = None
                            break
                        try:
                            obj = PagamentoCartao(data=data, viagem=v, pessoa=p, valor=valor, **extra)
                            break
                        except ValueError as exc:
                            self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                            extras = extra
                        except Exception as exc:
                            self._tela.mostra_erro(f"Erro inesperado: {exc}")
                            extras = extra
                    if extras is None and obj is None:
                        valores_base = dados
                        continue
                else:
                    raise DadosInvalidosError("Modalidade inválida.")
                if obj is None:
                    valores_base = dados
                    continue
                self._pagamentos.append(obj)
                self._tela.mostra_info("Pagamento registrado.")
                return
            except ValueError as exc:
                self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                valores_base = dados
            except DadosInvalidosError as exc:
                self._tela.mostra_erro(str(exc))
                valores_base = dados
            except Exception as exc:
                self._tela.mostra_erro(f"Erro inesperado: {exc}")
                valores_base = dados

    def excluir(self) -> None:
        if not self._pagamentos:
            self._tela.mostra_erro("Nenhum pagamento registrado.")
            return
        selecionado = self._tela.seleciona_pagamento(self._mapear_pagamentos())
        if isinstance(selecionado, dict) and "idx" in selecionado:
            alvo = self._pagamentos[selecionado["idx"]]
            self._pagamentos.remove(alvo)
            self._tela.mostra_info("Pagamento removido.")
            return
        viagem_id = self._tela.pega_id_viagem(); ident = self._tela.pega_identificacao()
        lista = [
            pg
            for pg in self._pagamentos
            if pg.viagem.id == viagem_id.strip() and pg.pessoa.identificacao == ident.strip()
        ]
        if not lista:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Pagamento não encontrado.")))
            return
        alvo = sorted(lista, key=lambda x: x.data, reverse=True)[0]
        self._pagamentos.remove(alvo)
        self._tela.mostra_info("Pagamento removido.")

    def listar_por_viagem(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens()) or self._tela.pega_id_viagem()
        pagamentos = self._mapear_pagamentos(self._por_viagem(viagem_id))
        self._tela.mostra_pagamentos(pagamentos)

    def verificar_status(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens()) or self._tela.pega_id_viagem()
        v = self._ctrl_viagem._buscar_por_id(viagem_id)  # type: ignore[attr-defined]
        if not v:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Viagem não encontrada.")))
            return
        total_pago = sum(pg.valor for pg in self._pagamentos if pg.viagem == v)
        falta = v.preco_total - total_pago
        if falta <= 0:
            self._tela.mostra_info(
                f"Viagem '{v.nome}' está quitada. Total: R$ {v.preco_total:.2f} | Pago: R$ {total_pago:.2f}."
            )
        else:
            self._tela.mostra_info(
                f"Total: R$ {v.preco_total:.2f} | Pago: R$ {total_pago:.2f} | Falta: R$ {falta:.2f}."
            )

    def saldo_por_pessoa(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens()) or self._tela.pega_id_viagem()
        v = self._ctrl_viagem._buscar_por_id(viagem_id)  # type: ignore[attr-defined]
        if not v:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Viagem não encontrada.")))
            return
        ident = self._tela.seleciona_pessoa(self._resumo_pessoas(v.participantes)) or self._tela.pega_identificacao()
        p = self._ctrl_pessoa._buscar_por_identificacao(ident)  # type: ignore
        if not p:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Pessoa não encontrada.")))
            return
        pagos = sum(pg.valor for pg in self._pagamentos if pg.viagem == v and pg.pessoa == p)
        if not v.participantes:
            self._tela.mostra_erro("Viagem sem participantes.")
            return
        cota = v.preco_total / len(v.participantes)
        saldo = cota - pagos
        self._tela.mostra_info(f"Cota: R$ {cota:.2f} | Pago: R$ {pagos:.2f} | Falta: R$ {saldo:.2f}")

    def abre_tela(self) -> None:
        ops = {1: self.incluir, 2: self.excluir, 3: self.listar_por_viagem, 4: self.saldo_por_pessoa, 5: self.verificar_status}
        while True:
            opc = self._tela.menu()
            if opc == 0:
                break
            ops[opc]()

    @property
    def pagamentos(self): return self._pagamentos
    @pagamentos.setter
    def pagamentos(self, novos): self._pagamentos = novos

    def _mapear_pagamentos(self, lista: list[Pagamento] | None = None) -> list[dict]:
        alvo = lista if lista is not None else self._pagamentos
        return [
            {
                "idx": idx,
                "pessoa": pg.pessoa.nome,
                "viagem": pg.viagem.nome,
                "viagem_id": pg.viagem.id,
                "data": pg.data.strftime("%d/%m/%Y"),
                "valor": pg.valor,
                "valor_formatado": f"R$ {pg.valor:.2f}",
                "detalhes": pg.detalhes(),
            }
            for idx, pg in enumerate(alvo)
        ]

    def _resumo_pessoas(self, pessoas=None) -> list[dict]:
        pessoas = pessoas if pessoas is not None else self._ctrl_pessoa.pessoas
        return [
            {
                "nome": p.nome,
                "identificacao": p.formatar_identificacao_amigavel(),
                "identificacao_raw": p.identificacao,
                "celular": p.formatar_celular_amigavel(),
            }
            for p in pessoas
        ]
