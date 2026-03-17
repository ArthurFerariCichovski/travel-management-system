
from typing import Optional
from entidade.pessoa import Pessoa
from utils.excecoes import DadosInvalidosError, RegistroNaoEncontradoError
from tela.tela_pessoa import TelaPessoa


class ControladorPessoa:
    def __init__(self) -> None:
        self._pessoas: list[Pessoa] = []
        self._tela = TelaPessoa()

    def _buscar_por_identificacao(self, identificacao: str):
        ident = identificacao.strip()
        for p in self._pessoas:
            if p.identificacao == ident:
                return p
        return None

    def incluir(self) -> None:
        valores = None
        while True:
            dados = self._tela.pega_dados(valores)
            if not dados:
                return
            try:
                if self._buscar_por_identificacao(dados["identificacao"]):
                    raise DadosInvalidosError("Já existe pessoa com essa identificação.")
                pessoa = Pessoa.from_strings(**dados)
                self._pessoas.append(pessoa)
                self._tela.mostra_mensagem("Pessoa incluída com sucesso.")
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
        dados = [
            {
                "nome": pessoa.nome,
                "identificacao": pessoa.formatar_identificacao_amigavel(),
                "identificacao_raw": pessoa.identificacao,
                "data_nascimento": pessoa.data_nascimento.strftime("%d/%m/%Y"),
                "celular": pessoa.formatar_celular_amigavel(),
            }
            for pessoa in self._pessoas
        ]
        self._tela.mostra_pessoas(dados)

    def excluir(self) -> None:
        ident = self._tela.seleciona_pessoa([{
            "nome": p.nome,
            "identificacao": p.formatar_identificacao_amigavel(),
            "identificacao_raw": p.identificacao,
            "data_nascimento": p.data_nascimento.strftime("%d/%m/%Y"),
            "celular": p.formatar_celular_amigavel(),
        } for p in self._pessoas]) or self._tela.pega_identificacao()
        pessoa = self._buscar_por_identificacao(ident)
        if not pessoa:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Pessoa não encontrada.")))
            return
        self._pessoas.remove(pessoa)
        self._tela.mostra_mensagem("Pessoa excluída.")

    def alterar(self) -> None:
        ident = self._tela.seleciona_pessoa([{
            "nome": p.nome,
            "identificacao": p.formatar_identificacao_amigavel(),
            "identificacao_raw": p.identificacao,
            "data_nascimento": p.data_nascimento.strftime("%d/%m/%Y"),
            "celular": p.formatar_celular_amigavel(),
        } for p in self._pessoas]) or self._tela.pega_identificacao()
        pessoa = self._buscar_por_identificacao(ident)
        if not pessoa:
            self._tela.mostra_erro(str(RegistroNaoEncontradoError("Pessoa não encontrada.")))
            return
        valores = {
            "nome": pessoa.nome,
            "celular": pessoa.celular,
            "identificacao": pessoa.identificacao,
            "data_nascimento_str": pessoa.data_nascimento.strftime("%d/%m/%Y"),
        }
        while True:
            dados = self._tela.pega_dados(valores)
            if not dados:
                return
            try:
                novo_ident = dados["identificacao"].strip()
                if novo_ident != pessoa.identificacao and self._buscar_por_identificacao(novo_ident):
                    raise DadosInvalidosError("Já existe pessoa com a nova identificação informada.")
                atualizado = Pessoa.from_strings(**dados)
                idx = self._pessoas.index(pessoa)
                self._pessoas[idx] = atualizado
                self._tela.mostra_mensagem("Dados atualizados.")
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

    def abre_tela(self) -> None:
        ops = {1: self.incluir, 2: self.alterar, 3: self.excluir, 4: self.listar}
        while True:
            opc = self._tela.menu()
            if opc == 0: break
            acao = ops.get(opc)
            acao() if acao else self._tela.mostra_erro("Opção inválida.")

    @property
    def pessoas(self) -> list[Pessoa]:
        return self._pessoas

    @pessoas.setter
    def pessoas(self, novas: list[Pessoa]) -> None:
        self._pessoas = novas
