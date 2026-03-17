
from collections import Counter, defaultdict
from controlador.controlador_viagem import ControladorViagem
from tela.tela_relatorios import TelaRelatorios


class ControladorRelatorios:
    def __init__(self, ctrl_viagem: ControladorViagem, ctrl_itinerario, ctrl_reserva) -> None:
        self._ctrl_viagem = ctrl_viagem
        self._ctrl_itinerario = ctrl_itinerario
        self._ctrl_reserva = ctrl_reserva
        self._tela = TelaRelatorios()

    def destinos_populares(self) -> None:
        destinos = [v.destino_principal for v in self._ctrl_viagem.viagens]
        cont = Counter(destinos)
        colunas = [("destino", "Destino", 240), ("quantidade", "Qtd. viagens", 130)]
        linhas = [
            {"destino": dest, "quantidade": qtd}
            for dest, qtd in cont.most_common()
        ]
        self._tela.mostra_lista("Destinos mais populares", linhas, colunas)

    def viagens_caras_baratas(self) -> None:
        vs = sorted(self._ctrl_viagem.viagens, key=lambda v: v.preco_total)
        if not vs:
            self._tela.mostra_erro("Sem viagens cadastradas."); return
        colunas = [("nome", "Viagem", 240), ("preco", "Preço total", 130)]
        top3_baratas = [
            {"nome": v.nome, "preco": f"R$ {v.preco_total:.2f}"}
            for v in vs[:3]
        ]
        top3_caras = [
            {"nome": v.nome, "preco": f"R$ {v.preco_total:.2f}"}
            for v in reversed(vs[-3:])
        ]
        self._tela.mostra_lista("Mais baratas (top 3)", top3_baratas, colunas)
        self._tela.mostra_lista("Mais caras (top 3)", top3_caras, colunas)

    def passeios_populares(self) -> None:
        nomes = [p.nome for d in self._ctrl_itinerario.dias for p in d.passeios]
        cont = Counter(nomes)
        colunas = [("passeio", "Passeio", 240), ("ocorrencias", "Ocorrências", 130)]
        linhas = [
            {"passeio": n, "ocorrencias": qtd}
            for n, qtd in cont.most_common()
        ]
        self._tela.mostra_lista("Passeios mais populares", linhas, colunas)

    def passeios_caros_baratos(self) -> None:
        todos = [p for d in self._ctrl_itinerario.dias for p in d.passeios]
        if not todos:
            self._tela.mostra_erro("Sem passeios cadastrados."); return
        todos = sorted(todos, key=lambda p: p.custo)
        colunas = [
            ("passeio", "Passeio", 240),
            ("local", "Local", 160),
            ("custo", "Custo", 110),
        ]
        bar = [
            {"passeio": p.nome, "local": p.local, "custo": f"R$ {p.custo:.2f}"}
            for p in todos[:3]
        ]
        car = [
            {"passeio": p.nome, "local": p.local, "custo": f"R$ {p.custo:.2f}"}
            for p in reversed(todos[-3:])
        ]
        self._tela.mostra_lista("Passeios mais baratos (top 3)", bar, colunas)
        self._tela.mostra_lista("Passeios mais caros (top 3)", car, colunas)

    def custos_hospedagem_por_viagem(self) -> None:
        soma = defaultdict(float)
        for r in self._ctrl_reserva.reservas:
            soma[r.viagem.nome] += r.valor
        colunas = [("viagem", "Viagem", 240), ("total", "Total hospedagem", 150)]
        linhas = [
            {"viagem": nome, "total": f"R$ {total:.2f}"}
            for nome, total in sorted(soma.items(), key=lambda x: x[1], reverse=True)
        ]
        self._tela.mostra_lista("Custos de hospedagem por viagem", linhas, colunas)

    def abre_tela(self) -> None:
        ops = {
            1: self.destinos_populares,
            2: self.viagens_caras_baratas,
            3: self.passeios_populares,
            4: self.passeios_caros_baratos,
            5: self.custos_hospedagem_por_viagem,
        }
        while True:
            op = self._tela.menu()
            if op == 0: break
            acao = ops.get(op)
            acao() if acao else self._tela.mostra_erro("Opção inválida.")
