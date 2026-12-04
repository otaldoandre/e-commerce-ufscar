from decimal import Decimal


def calcular_fidelidade(total: Decimal, pontos: int) -> tuple[Decimal, int]:
    pontos_resgatados = 100 if pontos >= 100 else 0
    if pontos_resgatados:
        total = max(total - Decimal('10.00'), Decimal('0.00'))

    pontos_atualizados = pontos - pontos_resgatados + int(total)
    return total, pontos_atualizados
