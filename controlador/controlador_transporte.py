
from typing import Optional
from tela.tela_transporte import TelaTransporte
from entidade.empresa import Empresa
from entidade.meio_transporte import MeioTransporte
from entidade.trecho import Trecho
from entidade.compra_trecho import CompraTrecho
from controlador.controlador_viagem import ControladorViagem


class ControladorTransporte:
    def __init__(self, ctrl_viagem: ControladorViagem) -> None:
        self._tela = TelaTransporte()
        self._empresas: list[Empresa] = []
        self._meios: list[MeioTransporte] = []
        self._trechos: list[Trecho] = []
        self._compras: list[CompraTrecho] = []
        self._ctrl_viagem = ctrl_viagem

    def _busca_empresa(self, nome: str) -> Optional[Empresa]:
        n = nome.strip()
        for e in self._empresas:
            if e.nome == n:
                return e
        return None

    def _busca_meio(self, codigo: str) -> Optional[MeioTransporte]:
        c = codigo.strip().upper()
        for m in self._meios:
            if m.codigo == c:
                return m
        return None

    def _busca_trecho(self, codigo: str) -> Optional[Trecho]:
        c = codigo.strip().upper()
        for t in self._trechos:
            if t.codigo == c:
                return t
        return None

    # Empresas
    def empresas_incluir(self) -> None:
        valores = None
        while True:
            d = self._tela.pega_empresa(valores=valores)
            if not d:
                return
            try:
                if self._busca_empresa(d["nome"]):
                    self._tela.erro("Já existe empresa com esse nome."); valores = d; continue
                self._empresas.append(Empresa(**d)); self._tela.info("Empresa incluída."); return
            except Exception as exc:
                self._tela.erro(str(exc)); valores = d

    def empresas_listar(self) -> None:
        self._tela.mostra_empresas(self._mapear_empresas())
    def empresas_excluir(self) -> None:
        selecionada = self._tela.seleciona_empresa(self._mapear_empresas())
        if not selecionada:
            return
        e = self._busca_empresa(selecionada.get("nome", ""))
        if not e:
            self._tela.erro("Empresa não encontrada."); return
        if any(t.empresa == e for t in self._trechos): self._tela.erro("Existe trecho vinculado a esta empresa."); return
        self._empresas.remove(e); self._tela.info("Empresa excluída.")
    def empresas_alterar(self) -> None:
        selecionada = self._tela.seleciona_empresa(self._mapear_empresas())
        if not selecionada:
            return
        e = self._busca_empresa(selecionada.get("nome", ""))
        if not e: self._tela.erro("Empresa não encontrada."); return
        valores = selecionada
        while True:
            d = self._tela.pega_empresa(valores=valores)
            if not d:
                return
            try:
                if d["nome"].strip()!=e.nome and self._busca_empresa(d["nome"]): self._tela.erro("Já existe empresa com o novo nome."); valores = d; continue
                idx = self._empresas.index(e); self._empresas[idx] = Empresa(**d); self._tela.info("Empresa alterada."); return
            except Exception as exc: self._tela.erro(str(exc)); valores = d

    # Meios
    def meios_incluir(self) -> None:
        valores = None
        while True:
            d = self._tela.pega_meio(valores=valores)
            if not d:
                return
            try:
                if self._busca_meio(d["codigo"]): self._tela.erro("Já existe meio com esse código."); valores = d; continue
                self._meios.append(MeioTransporte(**d)); self._tela.info("Meio incluído."); return
            except Exception as exc: self._tela.erro(str(exc)); valores = d
    def meios_listar(self) -> None:
        self._tela.mostra_meios(self._mapear_meios())
    def meios_excluir(self) -> None:
        selecionado = self._tela.seleciona_meio(self._mapear_meios())
        if not selecionado:
            return
        m = self._busca_meio(selecionado.get("codigo", ""))
        if not m: self._tela.erro("Meio não encontrado."); return
        if any(t.meio == m for t in self._trechos): self._tela.erro("Existe trecho vinculado a este meio."); return
        self._meios.remove(m); self._tela.info("Meio excluído.")
    def meios_alterar(self) -> None:
        selecionado = self._tela.seleciona_meio(self._mapear_meios())
        if not selecionado:
            return
        m = self._busca_meio(selecionado.get("codigo", ""))
        if not m: self._tela.erro("Meio não encontrado."); return
        valores = selecionado
        while True:
            d = self._tela.pega_meio(valores=valores)
            if not d:
                return
            try:
                if d["codigo"].strip().upper()!=m.codigo and self._busca_meio(d["codigo"]): self._tela.erro("Já existe meio com o novo código."); valores = d; continue
                idx = self._meios.index(m); self._meios[idx] = MeioTransporte(**d); self._tela.info("Meio alterado."); return
            except Exception as exc: self._tela.erro(str(exc)); valores = d

    # Trechos
    def trechos_incluir(self) -> None:
        if not self._empresas or not self._meios:
            self._tela.erro("Cadastre ao menos uma empresa e um meio antes de criar trechos.")
            return

        empresa_escolhida = self._tela.seleciona_empresa(self._mapear_empresas())
        if not empresa_escolhida:
            return
        meio_escolhido = self._tela.seleciona_meio(self._mapear_meios())
        if not meio_escolhido:
            return

        valores = {"empresa_nome": empresa_escolhida["nome"], "meio_codigo": meio_escolhido["codigo"]}
        while True:
            d = self._tela.pega_trecho(valores)
            if not d:
                return
            d["empresa_nome"] = empresa_escolhida["nome"]
            d["meio_codigo"] = meio_escolhido["codigo"]
            if self._busca_trecho(d["codigo"]): self._tela.erro("Já existe trecho com esse código."); valores = d; continue
            emp = self._busca_empresa(d["empresa_nome"]);
            if not emp: self._tela.erro("Empresa inexistente."); valores = d; continue
            meio = self._busca_meio(d["meio_codigo"]);
            if not meio: self._tela.erro("Meio inexistente."); valores = d; continue
            try:
                t = Trecho.from_strings(codigo=d["codigo"], origem=d["origem"], destino=d["destino"], data_str=d["data"], preco_str=d["preco"], empresa=emp, meio=meio)
                self._trechos.append(t); self._tela.info("Trecho incluído."); return
            except Exception as exc: self._tela.erro(str(exc)); valores = d
    def trechos_listar(self) -> None:
        self._tela.mostra_trechos(self._mapear_trechos())
    def trechos_excluir(self) -> None:
        selecionado = self._tela.seleciona_trecho(self._mapear_trechos())
        if not selecionado:
            return
        t = self._busca_trecho(selecionado.get("codigo", ""))
        if not t: self._tela.erro("Trecho não encontrado."); return
        if any(c.trecho==t for c in self._compras): self._tela.erro("Existe compra vinculada a este trecho."); return
        self._trechos.remove(t); self._tela.info("Trecho excluído.")
    def trechos_alterar(self) -> None:
        selecionado = self._tela.seleciona_trecho(self._mapear_trechos())
        if not selecionado:
            return
        t = self._busca_trecho(selecionado.get("codigo", ""))
        if not t: self._tela.erro("Trecho não encontrado."); return
        empresa_escolhida = self._tela.seleciona_empresa(self._mapear_empresas())
        if not empresa_escolhida:
            return
        meio_escolhido = self._tela.seleciona_meio(self._mapear_meios())
        if not meio_escolhido:
            return

        valores = {**selecionado, "empresa_nome": empresa_escolhida["nome"], "meio_codigo": meio_escolhido["codigo"]}
        while True:
            d = self._tela.pega_trecho(valores=valores)
            if not d:
                return
            d["empresa_nome"] = empresa_escolhida["nome"]
            d["meio_codigo"] = meio_escolhido["codigo"]
            emp = self._busca_empresa(d["empresa_nome"]);
            if not emp: self._tela.erro("Empresa inexistente."); valores = d; continue
            meio = self._busca_meio(d["meio_codigo"]);
            if not meio: self._tela.erro("Meio inexistente."); valores = d; continue
            if d["codigo"].strip().upper()!=t.codigo and self._busca_trecho(d["codigo"]): self._tela.erro("Já existe trecho com o novo código."); valores = d; continue
            try:
                novo = Trecho.from_strings(codigo=d["codigo"], origem=d["origem"], destino=d["destino"], data_str=d["data"], preco_str=d["preco"], empresa=emp, meio=meio)
                idx = self._trechos.index(t); self._trechos[idx] = novo; self._tela.info("Trecho alterado."); return
            except Exception as exc: self._tela.erro(str(exc)); valores = d

    # Compras
    def compra_incluir(self) -> None:
        viagens = self._ctrl_viagem.resumo_viagens()
        if not viagens:
            self._tela.erro("Cadastre uma viagem antes de registrar a compra.")
            return
        trechos = self._mapear_trechos()
        if not trechos:
            self._tela.erro("Cadastre ao menos um trecho para registrar compras.")
            return

        viagem_id = self._tela.seleciona_viagem(viagens)
        if not viagem_id:
            return
        trecho_escolhido = self._tela.seleciona_trecho(trechos)
        if not trecho_escolhido:
            return

        valores = {"viagem_id": viagem_id, "trecho_codigo": trecho_escolhido.get("codigo", ""), "quantidade": 1}
        while True:
            dados = self._tela.pega_compra(valores)
            if not dados:
                return
            viagem_id = viagem_id or dados.get("viagem_id", "")
            trecho_codigo = trecho_escolhido.get("codigo") or dados.get("trecho_codigo", "")
            try:
                viagem = self._ctrl_viagem._buscar_por_id(viagem_id)  # type: ignore[attr-defined]
                if not viagem:
                    raise ValueError("Viagem não encontrada.")
                trecho = self._busca_trecho(trecho_codigo)
                if not trecho:
                    raise ValueError("Trecho não encontrado.")
                compra = CompraTrecho(viagem=viagem, trecho=trecho, quantidade=int(dados["quantidade"]))
                self._compras.append(compra)
                self._tela.info("Compra registrada.")
                return
            except Exception as exc:
                self._tela.erro(str(exc))
                valores = {"viagem_id": viagem_id, "trecho_codigo": trecho_codigo, "quantidade": dados.get("quantidade", 1)}

    def compra_excluir(self) -> None:
        selecionada = self._tela.seleciona_compra(self._mapear_compras())
        if not isinstance(selecionada, dict):
            return
        viagem_id = selecionada.get("viagem_id", "")
        trecho_codigo = selecionada.get("trecho", "")
        alvo = next((c for c in self._compras if c.viagem.id == viagem_id.strip() and c.trecho.codigo == trecho_codigo), None)
        if not alvo:
            self._tela.erro("Compra não encontrada.")
            return
        try:
            alvo.viagem.remover_compra_trecho(alvo)
        except Exception as exc:
            self._tela.erro(str(exc))
            return
        self._compras.remove(alvo)
        self._tela.info("Compra removida.")

    def compra_listar_por_viagem(self) -> None:
        viagem_id = self._tela.seleciona_viagem(self._ctrl_viagem.resumo_viagens())
        if not viagem_id:
            return
        self._tela.mostra_compras([
            c for c in self._mapear_compras() if c.get("viagem_id") == viagem_id
        ])

    # menus
    def abre_empresas(self) -> None:
        ops = {1: self.empresas_incluir, 2: self.empresas_alterar, 3: self.empresas_excluir, 4: self.empresas_listar}
        while True:
            op = self._tela.menu_empresas()
            if op == 0:
                break
            ops[op]()

    def abre_meios(self) -> None:
        ops = {1: self.meios_incluir, 2: self.meios_alterar, 3: self.meios_excluir, 4: self.meios_listar}
        while True:
            op = self._tela.menu_meios()
            if op == 0:
                break
            ops[op]()

    def abre_trechos(self) -> None:
        ops = {1: self.trechos_incluir, 2: self.trechos_alterar, 3: self.trechos_excluir, 4: self.trechos_listar}
        while True:
            op = self._tela.menu_trechos()
            if op == 0:
                break
            ops[op]()

    def abre_compra(self) -> None:
        ops = {1: self.compra_incluir, 2: self.compra_excluir, 3: self.compra_listar_por_viagem}
        while True:
            op = self._tela.menu_compra()
            if op == 0:
                break
            ops[op]()

    def abre_tela(self) -> None:
        ops = {1: self.abre_empresas, 2: self.abre_meios, 3: self.abre_trechos, 4: self.abre_compra}
        while True:
            op = self._tela.menu()
            if op == 0:
                break
            ops[op]()

    # acesso
    @property
    def empresas(self): return self._empresas
    @property
    def meios(self): return self._meios
    @property
    def trechos(self): return self._trechos
    @property
    def compras(self): return self._compras
    @empresas.setter
    def empresas(self, v): self._empresas = v

    def _mapear_empresas(self) -> list[dict]:
        return [{"nome": empresa.nome, "cnpj": empresa.cnpj} for empresa in self._empresas]

    def _mapear_meios(self) -> list[dict]:
        return [{"codigo": meio.codigo, "descricao": meio.descricao} for meio in self._meios]

    def _mapear_trechos(self) -> list[dict]:
        return [
            {
                "codigo": trecho.codigo,
                "origem": trecho.origem,
                "destino": trecho.destino,
                "data": trecho.data.strftime("%d/%m/%Y"),
                "preco": f"{trecho.preco:.2f}",
                "empresa": trecho.empresa.nome,
                "meio": trecho.meio.codigo,
            }
            for trecho in self._trechos
        ]

    def _mapear_compras(self) -> list[dict]:
        return [
            {
                "viagem": compra.viagem.nome,
                "viagem_id": compra.viagem.id,
                "trecho": compra.trecho.codigo,
                "origem": compra.trecho.origem,
                "destino": compra.trecho.destino,
                "data": compra.trecho.data.strftime("%d/%m/%Y"),
                "quantidade": compra.quantidade,
            }
            for compra in self._compras
        ]
    @meios.setter
    def meios(self, v): self._meios = v
    @trechos.setter
    def trechos(self, v): self._trechos = v
    @compras.setter
    def compras(self, v): self._compras = v
