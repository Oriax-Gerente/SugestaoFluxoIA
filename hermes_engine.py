from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class EnquadramentoMCMV:
    faixa: str
    elegivel_mcmv: bool
    teto_imovel_ref: float
    dentro_teto_imovel: bool
    taxa_ref_aa: float
    fgts_apto_3anos: bool
    subsidio_elegivel: bool
    subsidio_estimado: float
    motivos_restricao: list[str]


def avaliar_mcmv_caixa(
    vgv: float,
    renda_bruta: float,
    num_dependentes: int,
    tempo_fgts_meses: int,
    situacao_subsidio: str,
    fgts_saldo: float = 0.0,
    teto_regiao_faixas_1_2: float = 270_000.0,
) -> EnquadramentoMCMV:
    """
    Avaliação referencial MCMV (parâmetros 2026) para apoio comercial.
    Não substitui a análise de crédito definitiva da CAIXA.
    """
    motivos: list[str] = []
    dep = max(0, int(num_dependentes))
    meses_fgts = max(0, int(tempo_fgts_meses))
    fgts_apto = meses_fgts >= 36

    if not fgts_apto and fgts_saldo > 0:
        motivos.append(
            f"FGTS com {meses_fgts} meses (< 36 meses exigidos para uso do saldo na aquisição)."
        )

    ja_obteve = situacao_subsidio == "Já obteve subsídio anteriormente"
    if ja_obteve:
        motivos.append("Histórico de subsídio anterior: bloqueia novo subsídio habitacional federal.")

    # Faixas de renda urbana (referência 2026)
    if renda_bruta <= 0:
        faixa = "Sem renda informada"
        elegivel = False
        teto_ref = teto_regiao_faixas_1_2
        taxa_ref = 0.0
        subsidio_elegivel = False
        subsidio_est = 0.0
    elif renda_bruta <= 3200.0:
        faixa = "Faixa 1 (até R$ 3.200)"
        elegivel = True
        teto_ref = teto_regiao_faixas_1_2
        taxa_ref = 4.25 if renda_bruta <= 2100.0 else (4.50 if renda_bruta <= 2800.0 else 4.75)
        subsidio_elegivel = not ja_obteve
    elif renda_bruta <= 5000.0:
        faixa = "Faixa 2 (R$ 3.200,01 a R$ 5.000)"
        elegivel = True
        teto_ref = teto_regiao_faixas_1_2
        taxa_ref = 5.00 if renda_bruta <= 3400.0 else (5.50 if renda_bruta <= 4000.0 else 6.50)
        subsidio_elegivel = not ja_obteve
    elif renda_bruta <= 9600.0:
        faixa = "Faixa 3 (R$ 5.000,01 a R$ 9.600)"
        elegivel = True
        teto_ref = 400_000.0
        taxa_ref = 7.66
        subsidio_elegivel = False
    elif renda_bruta <= 13000.0:
        faixa = "Faixa 4 / Classe Média (R$ 9.600,01 a R$ 13.000)"
        elegivel = True
        teto_ref = 600_000.0
        taxa_ref = 10.00
        subsidio_elegivel = False
    else:
        faixa = "Fora do MCMV (acima de R$ 13.000)"
        elegivel = False
        teto_ref = 0.0
        taxa_ref = 11.50
        subsidio_elegivel = False
        motivos.append("Renda acima do teto do MCMV; avaliar SBPE / Pró-Cotista.")

    dentro_teto = (vgv <= teto_ref) if (elegivel and teto_ref > 0) else False
    if elegivel and not dentro_teto:
        motivos.append(
            f"Valor do imóvel (R$ {vgv:,.2f}) acima do teto de referência da {faixa}."
        )

    # Estimativa paramétrica de subsídio (Faixas 1 e 2, decrescente com renda + bônus por dependentes)
    subsidio_est = 0.0
    if subsidio_elegivel and dentro_teto:
        if renda_bruta <= 1400.0:
            base = 55_000.0
        elif renda_bruta <= 3200.0:
            # Interpolação decrescente de R$ 55.000 até ~R$ 4.500
            fator = (renda_bruta - 1400.0) / (3200.0 - 1400.0)
            base = 55_000.0 - fator * (55_000.0 - 4_500.0)
        elif renda_bruta <= 4200.0:
            fator = (renda_bruta - 3200.0) / (4200.0 - 3200.0)
            base = 4_500.0 - fator * (4_500.0 - 1_500.0)
        else:
            base = 0.0

        bonus_dep = min(dep, 3) * 1_500.0 if base > 0 else 0.0
        subsidio_est = max(0.0, min(55_000.0, round(base + bonus_dep, 2)))

    return EnquadramentoMCMV(
        faixa=faixa,
        elegivel_mcmv=elegivel,
        teto_imovel_ref=teto_ref,
        dentro_teto_imovel=dentro_teto,
        taxa_ref_aa=taxa_ref,
        fgts_apto_3anos=fgts_apto,
        subsidio_elegivel=subsidio_elegivel,
        subsidio_estimado=subsidio_est,
        motivos_restricao=motivos,
    )


def hermes_sugestoes(contexto: dict[str, Any]) -> list[dict[str, str]]:
    """
    Motor HERMES: gera sugestões objetivas para melhorar enquadramento MCMV
    e viabilidade do fluxo de pagamento, independentemente do corretor.
    """
    sugestoes: list[dict[str, str]] = []
    vgv = float(contexto.get("vgv", 0.0))
    renda = float(contexto.get("renda", 0.0))
    dep = int(contexto.get("num_dependentes", 0))
    fgts_meses = int(contexto.get("tempo_fgts_meses", 0))
    fgts_saldo = float(contexto.get("fgts_saldo", 0.0))
    situacao_sub = str(contexto.get("situacao_subsidio", ""))
    subsidio_efetivo = float(contexto.get("subsidio_efetivo", 0.0))
    parc_obra = float(contexto.get("parc_obra", 0.0))
    saldo_financiar = float(contexto.get("saldo_financiar", 0.0))
    mcmv: EnquadramentoMCMV | None = contexto.get("mcmv")
    is_direta = bool(contexto.get("is_direta", False))

    if mcmv and mcmv.elegivel_mcmv and not mcmv.dentro_teto_imovel:
        diff = vgv - mcmv.teto_imovel_ref
        sugestoes.append({
            "tipo": "Enquadramento",
            "acao": (
                f"Imóvel excede o teto de referência em ~R$ {diff:,.2f}. "
                "Avalie unidade de tipologia/torre dentro do teto ou negociação de tabela para destravar o MCMV."
            ).replace(",", "X").replace(".", ",").replace("X", "."),
        })

    if situacao_sub == "Já obteve subsídio anteriormente":
        sugestoes.append({
            "tipo": "Elegibilidade",
            "acao": (
                "Cliente já obteve subsídio federal: descarte subsídio na proposta e foque em FGTS "
                "(se ≥ 36 meses), composição de renda familiar ou enquadramento em Faixa 3/4 / SBPE."
            ),
        })

    if fgts_saldo > 0 and fgts_meses < 36:
        faltam = 36 - fgts_meses
        sugestoes.append({
            "tipo": "FGTS",
            "acao": (
                f"Faltam {faltam} mês(es) para completar 36 meses de FGTS. "
                "Estruture a entrada com poupança/ato reforçado e deixe o FGTS previsto apenas para amortização futura (se elegível)."
            ),
        })

    if renda > 0 and parc_obra > renda * 0.30:
        sugestoes.append({
            "tipo": "Fluxo Obra",
            "acao": (
                "Parcela mensal da obra supera 30% da renda. Reduza % mensal na obra e compense com "
                "balões semestrais/anuais ou reforço no ato."
            ),
        })

    if not is_direta and renda > 3200.0 and renda <= 3600.0:
        sugestoes.append({
            "tipo": "Faixa MCMV",
            "acao": (
                "Renda próxima ao corte da Faixa 1 (R$ 3.200). Confirme se há variáveis não recorrentes "
                "na composição de renda que possam reenquadrar o cliente."
            ),
        })

    if not is_direta and renda > 5000.0 and renda <= 5500.0:
        sugestoes.append({
            "tipo": "Faixa MCMV",
            "acao": (
                "Renda próxima ao limite da Faixa 2 (R$ 5.000). Revise a composição de proponentes "
                "para evitar salto para Faixa 3 (sem subsídio)."
            ),
        })

    if subsidio_efetivo > 0 and saldo_financiar > 0:
        sugestoes.append({
            "tipo": "Estrutura",
            "acao": (
                "Subsídio estimado ativo: use-o como alavanca de entrada/redução do saldo financiado "
                "e valide com o correspondente CAIXA antes da assinatura do contrato de gaveta/reserva."
            ),
        })

    if dep >= 2 and renda <= 5000.0 and situacao_sub != "Já obteve subsídio anteriormente":
        sugestoes.append({
            "tipo": "Prioridade Social",
            "acao": (
                f"Perfil com {dep} dependente(s) em faixa subsidiada: priorize documentação de composição "
                "familiar e eventuais critérios de prioridade do empreendimento."
            ),
        })

    if not sugestoes:
        sugestoes.append({
            "tipo": "OK",
            "acao": "Parâmetros consistentes com o enquadramento atual. Siga para simulação SAC/PRICE e validação documental.",
        })

    return sugestoes