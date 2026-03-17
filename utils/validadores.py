
from __future__ import annotations

import re
from abc import ABC


class ValidadorAbstrato(ABC):
    """Fornece rotinas de validação reutilizadas pelas entidades."""

    @staticmethod
    def somente_digitos(s: str) -> str:
        return "".join(ch for ch in s if ch.isdigit())

    @classmethod
    def valida_cpf(cls, cpf: str) -> bool:
        numeros = cls.somente_digitos(cpf)
        if len(numeros) != 11 or numeros == numeros[0] * 11:
            return False
        soma = sum(int(numeros[i]) * (10 - i) for i in range(9))
        d1 = (soma * 10) % 11
        if d1 == 10:
            d1 = 0
        if d1 != int(numeros[9]):
            return False
        soma = sum(int(numeros[i]) * (11 - i) for i in range(10))
        d2 = (soma * 10) % 11
        if d2 == 10:
            d2 = 0
        return d2 == int(numeros[10])

    @classmethod
    def valida_passaporte(cls, passaporte: str) -> bool:
        return bool(re.fullmatch(r"[A-Za-z]{2}[A-Za-z0-9]{6,9}", passaporte.strip()))

    @classmethod
    def valida_celular(cls, cel: str) -> bool:
        digitos = cls.somente_digitos(cel)
        return 9 <= len(digitos) <= 11

    @classmethod
    def _luhn_ok(cls, numero: str) -> bool:
        numeros = cls.somente_digitos(numero)
        if not (13 <= len(numeros) <= 19):
            return False
        total, alterna = 0, False
        for ch in numeros[::-1]:
            d = int(ch)
            if alterna:
                d *= 2
                if d > 9:
                    d -= 9
            total += d
            alterna = not alterna
        return total % 10 == 0

    @classmethod
    def valida_cartao(cls, numero: str) -> bool:
        return cls._luhn_ok(numero)

    @classmethod
    def valida_email(cls, email: str) -> bool:
        return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()))

    @classmethod
    def valida_chave_pix(cls, chave: str) -> bool:
        ch = chave.strip()
        if not ch:
            return False
        if cls.valida_email(ch):
            return True
        if cls.valida_cpf(ch):
            return True
        digitos = cls.somente_digitos(ch)
        if 9 <= len(digitos) <= 11:
            return True
        return False


__all__ = ["ValidadorAbstrato"]
