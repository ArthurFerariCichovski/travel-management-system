from __future__ import annotations

from datetime import date, datetime
from uuid import uuid4
from typing import Dict, Iterable, List, TYPE_CHECKING

from entidade.pessoa import Pessoa

if TYPE_CHECKING:
    from entidade.compra_trecho import CompraTrecho
    from entidade.itinerario import ItinerarioDia
    from entidade.passeio import Passeio
    from entidade.reserva_hospedagem import ReservaHospedagem


class Viagem:
    """Entidade que representa uma viagem e seus relacionamentos agregados."""

    def __init__(
        self,
        nome: str,
        data_inicio: date,
        data_fim: date,
        destino_principal: str,
        valor_base: float,
        participantes: Iterable[Pessoa] | None = None,
        reservas_hospedagem: Iterable["ReservaHospedagem"] | None = None,
        dias_itinerario: Iterable["ItinerarioDia"] | None = None,
        compras_trecho: Iterable["CompraTrecho"] | None = None,
        viagem_id: str | None = None,
    ) -> None:
        self._id: str = viagem_id or uuid4().hex
        self._nome: str
        self._data_inicio: date
        self._data_fim: date
        self._destino_principal: str
        self._valor_base: float
        self._participantes: List[Pessoa] = []
        self._reservas_hospedagem: List["ReservaHospedagem"] = []
        self._dias_itinerario: Dict[date, "ItinerarioDia"] = {}
        self._compras_trecho: List["CompraTrecho"] = []

        self.nome = nome
        self.data_inicio = data_inicio
        self.data_fim = data_fim
        self.destino_principal = destino_principal
        self.valor_base = valor_base

        if participantes is not None:
            for participante in participantes:
                self.adiciona_participante(participante)
        if reservas_hospedagem is not None:
            for reserva in reservas_hospedagem:
                self.adiciona_reserva(reserva)
        if dias_itinerario is not None:
            for dia in dias_itinerario:
                self._registrar_dia(dia)
        if compras_trecho is not None:
            for compra in compras_trecho:
                self._registrar_compra_trecho(compra)

    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, value: str) -> None:
        valor_normalizado = str(value).strip()
        if not valor_normalizado:
            raise ValueError("Nome da viagem não pode ser vazio.")
        self._nome = valor_normalizado

    @property
    def data_inicio(self) -> date:
        return self._data_inicio

    @data_inicio.setter
    def data_inicio(self, value: date) -> None:
        if isinstance(value, datetime):
            value = value.date()
        if not isinstance(value, date):
            raise ValueError("data_inicio deve ser datetime.date")
        self._data_inicio = value
        if hasattr(self, "_data_fim"):
            self._validar_periodo()

    @property
    def data_fim(self) -> date:
        return self._data_fim

    @data_fim.setter
    def data_fim(self, value: date) -> None:
        if isinstance(value, datetime):
            value = value.date()
        if not isinstance(value, date):
            raise ValueError("data_fim deve ser datetime.date")
        self._data_fim = value
        if hasattr(self, "_data_inicio"):
            self._validar_periodo()

    @property
    def destino_principal(self) -> str:
        return self._destino_principal

    @destino_principal.setter
    def destino_principal(self, value: str) -> None:
        valor_normalizado = str(value).strip()
        if not valor_normalizado:
            raise ValueError("Destino principal não pode ser vazio.")
        self._destino_principal = valor_normalizado

    @property
    def valor_base(self) -> float:
        return self._valor_base

    @valor_base.setter
    def valor_base(self, value: float) -> None:
        try:
            valor_float = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("valor_base deve ser numérico.") from exc
        if valor_float < 0:
            raise ValueError("valor_base não pode ser negativo.")
        self._valor_base = valor_float

    @property
    def preco_total(self) -> float:
        total = self._valor_base
        total += sum(reserva.valor for reserva in self._reservas_hospedagem)
        total += sum(
            passeio.custo
            for dia in self._dias_itinerario.values()
            for passeio in dia.passeios
        )
        total += sum(
            compra.trecho.preco * compra.quantidade
            for compra in self._compras_trecho
        )
        return total

    @property
    def participantes(self) -> List[Pessoa]:
        return list(self._participantes)

    @participantes.setter
    def participantes(self, value: List[Pessoa]) -> None:
        if any(not isinstance(p, Pessoa) for p in value):
            raise ValueError("Participantes devem ser instâncias de Pessoa.")
        self._participantes = list(value)

    @property
    def reservas_hospedagem(self) -> List["ReservaHospedagem"]:
        return list(self._reservas_hospedagem)

    @property
    def dias_itinerario(self) -> List["ItinerarioDia"]:
        return sorted(self._dias_itinerario.values(), key=lambda dia: dia.data)

    @property
    def compras_trecho(self) -> List["CompraTrecho"]:
        return list(self._compras_trecho)

    def adiciona_participante(self, pessoa: Pessoa) -> None:
        if pessoa in self._participantes:
            raise ValueError("Participante já está na viagem.")
        self._participantes.append(pessoa)

    def remove_participante(self, pessoa: Pessoa) -> None:
        if pessoa not in self._participantes:
            raise ValueError("Participante não encontrado na viagem.")
        self._participantes.remove(pessoa)

    def adiciona_reserva(self, reserva: "ReservaHospedagem") -> None:
        self._registrar_reserva(reserva, validar_periodo=True)

    def remove_reserva(self, reserva: "ReservaHospedagem") -> None:
        if reserva not in self._reservas_hospedagem:
            raise ValueError("Reserva não encontrada nesta viagem.")
        self._reservas_hospedagem.remove(reserva)

    def remove_dia_itinerario(self, dia: "ItinerarioDia") -> None:
        existente = self._dias_itinerario.get(dia.data)
        if existente is not dia:
            raise ValueError("Dia informado não pertence a esta viagem.")
        del self._dias_itinerario[dia.data]

    def remover_compra_trecho(self, compra: "CompraTrecho") -> None:
        if compra not in self._compras_trecho:
            raise ValueError("Compra de trecho não registrada nesta viagem.")
        self._compras_trecho.remove(compra)

    @classmethod
    def from_strings(
        cls,
        nome: str,
        data_inicio_str: str,
        data_fim_str: str,
        destino_principal: str,
        valor_base_str: str,
        viagem_id: str | None = None,
    ) -> "Viagem":
        try:
            di = datetime.strptime(data_inicio_str.strip(), "%d/%m/%Y").date()
            df = datetime.strptime(data_fim_str.strip(), "%d/%m/%Y").date()
        except ValueError as exc:
            raise ValueError("Datas inválidas. Use o formato dd/mm/aaaa.") from exc
        try:
            preco = float(valor_base_str.replace(",", "."))
        except Exception as exc:
            raise ValueError("Valor base inválido.") from exc
        return cls(
            nome=nome,
            data_inicio=di,
            data_fim=df,
            destino_principal=destino_principal,
            valor_base=preco,
            viagem_id=viagem_id,
        )

    def _validar_periodo(self) -> None:
        if self._data_fim < self._data_inicio:
            raise ValueError("data_fim não pode ser anterior à data_inicio.")

    # ---- Métodos internos para composição ----

    def _registrar_reserva(self, reserva: "ReservaHospedagem", validar_periodo: bool = False) -> None:
        if reserva.viagem is not self:
            raise ValueError("Reserva pertence a outra viagem.")
        if reserva in self._reservas_hospedagem:
            return
        if validar_periodo:
            for existente in self._reservas_hospedagem:
                mesmo_responsavel = existente.responsavel == reserva.responsavel
                periodo_sobreposto = (
                    reserva.check_in < existente.check_out and reserva.check_out > existente.check_in
                )
                if mesmo_responsavel and periodo_sobreposto:
                    raise ValueError(
                        "Já existe uma reserva para {nome} que se sobrepõe a este período.".format(
                            nome=reserva.responsavel.nome
                        )
                    )
        self._reservas_hospedagem.append(reserva)

    def _registrar_dia(self, dia: "ItinerarioDia") -> None:
        if dia.viagem is not self:
            raise ValueError("Dia de itinerário pertence a outra viagem.")
        existente = self._dias_itinerario.get(dia.data)
        if existente and existente is not dia:
            raise ValueError("Já existe dia de itinerário cadastrado para esta data.")
        self._dias_itinerario[dia.data] = dia

    def _registrar_passeio(self, dia: "ItinerarioDia", passeio: "Passeio") -> None:
        if dia.viagem is not self:
            raise ValueError("Passeio associado a dia de outra viagem.")
        if passeio not in dia.passeios:
            dia.passeios.append(passeio)

    def _registrar_compra_trecho(self, compra: "CompraTrecho") -> None:
        if compra.viagem is not self:
            raise ValueError("Compra de trecho pertence a outra viagem.")
        if compra in self._compras_trecho:
            return
        self._compras_trecho.append(compra)
