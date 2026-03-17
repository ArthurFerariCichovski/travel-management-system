
from typing import Optional
import random

from utils.excecoes import DadosInvalidosError, RegistroNaoEncontradoError

from entidade.viagem import Viagem
from tela.tela_viagem import TelaViagem
from controlador.controlador_pessoa import ControladorPessoa


class ControladorViagem:
    def __init__(self, ctrl_pessoa: ControladorPessoa) -> None:
        self._viagens: list[Viagem] = []
        self._tela = TelaViagem()
        self._ctrl_pessoa = ctrl_pessoa

    def _buscar_por_id(self, viagem_id: str) -> Optional[Viagem]:
        ident = viagem_id.strip()
        for viagem in self._viagens:
            if viagem.id == ident:
                return viagem
        return None

    def incluir(self) -> None:
        valores = None
        while True:
            dados = self._tela.pega_dados(valores)
            if not dados:
                return
            try:
                nova = Viagem.from_strings(**dados, viagem_id=self._gerar_id())
                self._viagens.append(nova)
                self._tela.mostra_info(f"Viagem criada com id {nova.id}.")
                return
            except ValueError as exc:
                self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                valores = dados
            except DadosInvalidosError as exc:
                self._tela.mostra_erro(str(exc))
                valores = dados
            except Exception as exc:
                self._tela.mostra_erro(f"Erro inesperado: {exc}")
                valores = dados

    def listar(self) -> None:
        self._tela.mostra_viagens(self._montar_resumo_viagens())

    def excluir(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._montar_resumo_viagens()) or self._tela.pega_id()
        try:
            alvo = self._buscar_por_id(viagem_id)
            if not alvo:
                raise RegistroNaoEncontradoError("Viagem não encontrada.")
            self._viagens.remove(alvo)
            self._tela.mostra_info("Viagem excluída.")
        except (DadosInvalidosError, RegistroNaoEncontradoError) as exc:
            self._tela.mostra_erro(str(exc))
        except Exception as exc:
            self._tela.mostra_erro(f"Erro inesperado: {exc}")

    def alterar(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._montar_resumo_viagens()) or self._tela.pega_id()
        alvo = self._buscar_por_id(viagem_id)
        if not alvo:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Viagem não encontrada.")))
            return
        valores = {
            "nome": alvo.nome,
            "destino_principal": alvo.destino_principal,
            "data_inicio_str": alvo.data_inicio.strftime("%d/%m/%Y"),
            "data_fim_str": alvo.data_fim.strftime("%d/%m/%Y"),
            "valor_base_str": f"{alvo.valor_base:.2f}",
        }
        while True:
            dados = self._tela.pega_dados(valores)
            if not dados:
                return
            try:
                novo_nome = dados["nome"].strip()
                if novo_nome != alvo.nome and any(v.nome == novo_nome for v in self._viagens):
                    raise DadosInvalidosError("Já existe viagem com o novo nome informado.")
                viagem_nova = Viagem.from_strings(**dados)
                alvo.nome = novo_nome
                alvo.data_inicio = viagem_nova.data_inicio
                alvo.data_fim = viagem_nova.data_fim
                alvo.destino_principal = viagem_nova.destino_principal
                alvo.valor_base = viagem_nova.valor_base
                self._tela.mostra_info("Dados da viagem atualizados.")
                return
            except ValueError as exc:
                self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                valores = dados
            except DadosInvalidosError as exc:
                self._tela.mostra_erro(str(exc))
                valores = dados
            except Exception as exc:
                self._tela.mostra_erro(f"Erro inesperado: {exc}")
                valores = dados

    def gerenciar_participantes(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._montar_resumo_viagens()) or self._tela.pega_id()
        viagem = self._buscar_por_id(viagem_id)
        if not viagem:
            self._tela.mostra_erro("Viagem não encontrada.")
            return
        while True:
            op = self._tela.menu_participantes()
            if op == 0:
                break
            if op == 1:
                ident = self._tela.seleciona_pessoa(self._mapear_pessoas()) or self._tela.pega_identificacao_participante("Identificação da pessoa a adicionar: ")
                pessoa = self._ctrl_pessoa._buscar_por_identificacao(ident)
                if not pessoa:
                    self._tela.mostra_erro(str(RegistroNaoEncontradoError("Pessoa não encontrada. Cadastre-a.")))
                    continue
                try:
                    viagem.adiciona_participante(pessoa)
                    self._tela.mostra_info("Participante adicionado.")
                except ValueError as exc:
                    self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                except Exception as exc:
                    self._tela.mostra_erro(f"Erro inesperado: {exc}")
            elif op == 2:
                ident = self._tela.seleciona_participante([
                    {
                        "nome": p.nome,
                        "identificacao": p.formatar_identificacao_amigavel(),
                        "identificacao_raw": p.identificacao,
                        "celular": p.formatar_celular_amigavel(),
                    }
                    for p in viagem.participantes
                ]) or self._tela.pega_identificacao_participante("Identificação da pessoa a remover: ")
                pessoa = self._ctrl_pessoa._buscar_por_identificacao(ident)
                if not pessoa:
                    self._tela.mostra_erro(str(RegistroNaoEncontradoError("Pessoa não encontrada.")))
                    continue
                try:
                    viagem.remove_participante(pessoa)
                    self._tela.mostra_info("Participante removido.")
                except ValueError as exc:
                    self._tela.mostra_erro(str(DadosInvalidosError(str(exc))))
                except Exception as exc:
                    self._tela.mostra_erro(f"Erro inesperado: {exc}")
            elif op == 3:
                participantes = [
                    {"nome": pessoa.nome, "identificacao": pessoa.identificacao}
                    for pessoa in viagem.participantes
                ]
                self._tela.mostra_participantes({"nome": viagem.nome, "participantes": participantes})

    def abre_tela(self) -> None:
        ops = {
            1: self.incluir,
            2: self.alterar,
            3: self.excluir,
            4: self.listar,
            5: self.gerenciar_participantes,
        }
        while True:
            opc = self._tela.menu()
            if opc == 0:
                break
            ops[opc]()

    @property
    def viagens(self) -> list[Viagem]:
        return self._viagens

    @viagens.setter
    def viagens(self, novas: list[Viagem]) -> None:
        self._viagens = novas

    def _gerar_id(self) -> str:
        existentes = {v.id for v in self._viagens}
        while True:
            novo = f"{random.randint(0, 9999):04d}"
            if novo not in existentes:
                return novo

    def _montar_resumo_viagens(self) -> list[dict]:
        return [
            {
                "id": viagem.id,
                "nome": viagem.nome,
                "destino": viagem.destino_principal,
                "periodo": f"{viagem.data_inicio:%d/%m/%Y} a {viagem.data_fim:%d/%m/%Y}",
                "valor_base": f"R$ {viagem.valor_base:.2f}",
                "preco_total": f"R$ {viagem.preco_total:.2f}",
                "participantes": len(viagem.participantes),
            }
            for viagem in self._viagens
        ]

    def resumo_viagens(self) -> list[dict]:
        """Retorna dados tabulares para exibição ou seleção de viagens."""
        return self._montar_resumo_viagens()

    def _mapear_pessoas(self) -> list[dict]:
        return [
            {
                "nome": p.nome,
                "identificacao": p.formatar_identificacao_amigavel(),
                "identificacao_raw": p.identificacao,
                "celular": p.formatar_celular_amigavel(),
            }
            for p in self._ctrl_pessoa.pessoas
        ]
