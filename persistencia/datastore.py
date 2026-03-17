
import pickle
from datetime import datetime
from entidade.pessoa import Pessoa
from entidade.viagem import Viagem
from entidade.pagamento import Pagamento, PagamentoDinheiro, PagamentoPix, PagamentoCartao
from entidade.empresa import Empresa
from entidade.meio_transporte import MeioTransporte
from entidade.trecho import Trecho
from entidade.compra_trecho import CompraTrecho
from entidade.passeio import Passeio
from entidade.itinerario import ItinerarioDia
from entidade.reserva_hospedagem import ReservaHospedagem


def _d2s(d): return d.strftime("%Y-%m-%d")  # ISO para JSON
def _s2br(s): return datetime.strptime(s, "%Y-%m-%d").strftime("%d/%m/%Y")


class SistemaDAO:
    def __init__(self, ctrl_pessoa, ctrl_viagem, ctrl_pagamento, ctrl_transporte, ctrl_itinerario, ctrl_reserva):
        self.ctrl_pessoa = ctrl_pessoa
        self.ctrl_viagem = ctrl_viagem
        self.ctrl_pagamento = ctrl_pagamento
        self.ctrl_transporte = ctrl_transporte
        self.ctrl_itinerario = ctrl_itinerario
        self.ctrl_reserva = ctrl_reserva

    def dump(self) -> dict:
        pessoas = [{
            "nome": p.nome, "celular": p.celular, "identificacao": p.identificacao, "data_nascimento": _d2s(p.data_nascimento),
        } for p in self.ctrl_pessoa.pessoas]

        viagens = [{
            "id": v.id,
            "nome": v.nome,
            "data_inicio": _d2s(v.data_inicio),
            "data_fim": _d2s(v.data_fim),
            "destino_principal": v.destino_principal,
            "valor_base": v.valor_base,
            "participantes_identificacoes": [p.identificacao for p in v.participantes],
        } for v in self.ctrl_viagem.viagens]

        pagamentos = []
        for pg in self.ctrl_pagamento.pagamentos:
            base = {
                "data": _d2s(pg.data),
                "valor": pg.valor,
                "viagem_id": pg.viagem.id,
                "viagem_nome": pg.viagem.nome,
                "pessoa_identificacao": pg.pessoa.identificacao,
            }
            if isinstance(pg, PagamentoDinheiro): base["tipo"] = "Dinheiro"
            elif isinstance(pg, PagamentoPix): base.update({"tipo": "Pix", "cpf_pagador": pg.cpf_pagador, "chave_pix": pg.chave_pix})
            elif isinstance(pg, PagamentoCartao): base.update({"tipo": "Cartao", "numero": pg.numero, "bandeira": pg.bandeira, "parcelas": pg.parcelas})
            pagamentos.append(base)

        empresas = [{"nome": e.nome, "cnpj": e.cnpj} for e in self.ctrl_transporte.empresas]
        meios = [{"codigo": m.codigo, "descricao": m.descricao} for m in self.ctrl_transporte.meios]
        trechos = [{
            "codigo": t.codigo, "origem": t.origem, "destino": t.destino, "data": _d2s(t.data),
            "preco": t.preco, "empresa_nome": t.empresa.nome, "meio_codigo": t.meio.codigo
        } for t in self.ctrl_transporte.trechos]
        compras = [
            {
                "viagem_id": c.viagem.id,
                "viagem_nome": c.viagem.nome,
                "trecho_codigo": c.trecho.codigo,
                "quantidade": c.quantidade,
            }
            for c in self.ctrl_transporte.compras
        ]

        itinerarios = [{
            "viagem_id": d.viagem.id,
            "viagem_nome": d.viagem.nome,
            "data": _d2s(d.data),
            "passeios": [
                {
                    "nome": p.nome,
                    "local": p.local,
                    "horario_inicio": p.horario_inicio.strftime("%H:%M"),
                    "horario_fim": p.horario_fim.strftime("%H:%M"),
                    "custo": p.custo,
                }
                for p in d.passeios
            ],
        } for d in self.ctrl_itinerario.dias]

        reservas = [{
            "viagem_id": r.viagem.id,
            "viagem_nome": r.viagem.nome,
            "responsavel_ident": r.responsavel.identificacao,
            "local": r.local,
            "cidade": r.cidade,
            "check_in": _d2s(r.check_in),
            "check_out": _d2s(r.check_out),
            "valor": r.valor,
        } for r in self.ctrl_reserva.reservas]

        return {
            "pessoas": pessoas, "viagens": viagens, "pagamentos": pagamentos,
            "empresas": empresas, "meios": meios, "trechos": trechos, "compras_trecho": compras,
            "itinerarios": itinerarios, "reservas": reservas
        }

    def save(self, path: str):
        with open(path, "wb") as f:
            pickle.dump(self.dump(), f)

    def load(self, path: str):
        with open(path, "rb") as f:
            data = pickle.load(f)

        # pessoas
        pessoas_objs = []; ident_map = {}
        for pd in data.get("pessoas", []):
            p = Pessoa.from_strings(
                nome=pd["nome"], celular=pd["celular"], identificacao=pd["identificacao"],
                data_nascimento_str=_s2br(pd["data_nascimento"])
            )
            pessoas_objs.append(p); ident_map[p.identificacao] = p
        self.ctrl_pessoa.pessoas = pessoas_objs

        # viagens
        viagens_objs = []
        viagem_map: dict[str, Viagem] = {}
        viagem_nome_map: dict[str, Viagem] = {}
        for vd in data.get("viagens", []):
            v = Viagem.from_strings(
                nome=vd["nome"],
                data_inicio_str=_s2br(vd["data_inicio"]),
                data_fim_str=_s2br(vd["data_fim"]),
                destino_principal=vd["destino_principal"],
                valor_base_str=str(vd.get("valor_base", vd.get("preco_total", 0))),
                viagem_id=vd.get("id"),
            )
            for ident in vd.get("participantes_identificacoes", []):
                if ident in ident_map:
                    try:
                        v.adiciona_participante(ident_map[ident])
                    except ValueError:
                        continue
            viagens_objs.append(v)
            viagem_map[v.id] = v
            viagem_nome_map[v.nome] = v
        self.ctrl_viagem.viagens = viagens_objs

        # pagamentos
        pagamentos_objs = []
        for pgd in data.get("pagamentos", []):
            v = viagem_map.get(pgd.get("viagem_id")) or viagem_nome_map.get(pgd.get("viagem_nome", ""))
            p = ident_map.get(pgd["pessoa_identificacao"])
            if not v or not p: continue
            data_pg = _s2br(pgd["data"]); valor = float(pgd["valor"]); tipo = pgd["tipo"]
            if tipo == "Dinheiro":
                obj = PagamentoDinheiro(data=Pagamento.parse_data(data_pg), viagem=v, pessoa=p, valor=valor)
            elif tipo == "Pix":
                obj = PagamentoPix(data=Pagamento.parse_data(data_pg), viagem=v, pessoa=p, valor=valor, cpf_pagador=pgd.get("cpf_pagador",""), chave_pix=pgd.get("chave_pix",""))
            elif tipo == "Cartao":
                obj = PagamentoCartao(data=Pagamento.parse_data(data_pg), viagem=v, pessoa=p, valor=valor, numero=pgd.get("numero",""), bandeira=pgd.get("bandeira",""), parcelas=int(pgd.get("parcelas",1)))
            else: continue
            pagamentos_objs.append(obj)
        self.ctrl_pagamento.pagamentos = pagamentos_objs

        # transporte
        empresas_objs = [Empresa(**e) for e in data.get("empresas", [])]
        self.ctrl_transporte.empresas = empresas_objs; empresa_map = {e.nome: e for e in empresas_objs}
        meios_objs = [MeioTransporte(**m) for m in data.get("meios", [])]
        self.ctrl_transporte.meios = meios_objs; meio_map = {m.codigo: m for m in meios_objs}

        trechos_objs = []; trecho_map = {}
        for td in data.get("trechos", []):
            emp = empresa_map.get(td["empresa_nome"]); meio = meio_map.get(td["meio_codigo"])
            if not emp or not meio: continue
            t = Trecho.from_strings(
                codigo=td["codigo"], origem=td["origem"], destino=td["destino"],
                data_str=_s2br(td["data"]), preco_str=str(td["preco"]), empresa=emp, meio=meio
            )
            trechos_objs.append(t); trecho_map[t.codigo] = t
        self.ctrl_transporte.trechos = trechos_objs

        compras_objs = []
        for cd in data.get("compras_trecho", []):
            v = viagem_map.get(cd.get("viagem_id")) or viagem_nome_map.get(cd.get("viagem_nome", ""))
            t = trecho_map.get(cd["trecho_codigo"])
            if not v or not t: continue
            try:
                compras_objs.append(CompraTrecho(viagem=v, trecho=t, quantidade=int(cd.get("quantidade",1))))
            except Exception: continue
        self.ctrl_transporte.compras = compras_objs

        # itinerários
        dias_objs = []
        for idd in data.get("itinerarios", []):
            v = viagem_map.get(idd.get("viagem_id")) or viagem_nome_map.get(idd.get("viagem_nome", ""));
            if not v: continue
            dia = ItinerarioDia.from_strings(viagem=v, data_str=_s2br(idd["data"]))
            for p in idd.get("passeios", []):
                try:
                    passeio_obj = Passeio.from_strings(
                        nome=p["nome"],
                        local=p.get("local", ""),
                        horario_inicio_str=p.get("horario_inicio", "00:00"),
                        horario_fim_str=p.get("horario_fim", "00:01"),
                        custo_str=str(p.get("custo", 0.0)),
                    )
                    dia.adiciona_passeio(passeio_obj)
                except Exception:
                    continue
            dias_objs.append(dia)
        self.ctrl_itinerario.dias = dias_objs

        # reservas
        reservas_objs = []
        for rd in data.get("reservas", []):
            v = viagem_map.get(rd.get("viagem_id")) or viagem_nome_map.get(rd.get("viagem_nome", ""))
            resp = ident_map.get(rd["responsavel_ident"])
            if not v or not resp: continue
            try:
                r = ReservaHospedagem.from_strings(
                    viagem=v, responsavel=resp, local=rd["local"], cidade=rd["cidade"],
                    check_in_str=_s2br(rd["check_in"]), check_out_str=_s2br(rd["check_out"]), valor_str=str(rd["valor"]),
                )
                reservas_objs.append(r)
            except Exception:
                continue
        try:
            self.ctrl_reserva.reservas = reservas_objs
        except Exception as exc:
            raise ValueError(f"Reservas inválidas no arquivo: {exc}") from exc


# Mantém compatibilidade com o nome anterior
DataStore = SistemaDAO
