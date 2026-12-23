import uuid
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from hermes_engine import avaliar_mcmv_caixa, hermes_sugestoes

st.set_page_config(
    page_title="Simulador de Fluxo de Pagamento",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

TEMAS = {
    "Claro (Windows)": {
        "app_bg": "#F3F3F3",
        "header_bg": "#F3F3F3",
        "sidebar_bg": "#FFFFFF",
        "sidebar_border": "#D4D4D4",
        "card_bg": "#FFFFFF",
        "card_border": "#CFCFCF",
        "card_shadow": "0 1px 2px rgba(0, 0, 0, 0.05)",
        "input_bg": "#FFFFFF",
        "input_text": "#111111",
        "input_border": "#B8B8B8",
        "placeholder_color": "#6E6E6E",
        "label_color": "#262626",
        "text_main": "#141414",
        "text_muted": "#3D3D3D",
        "th_bg": "#E4E4E4",
        "accent_primary": "#005A9E",
        "accent_construtora": "#0E6B0E",
        "accent_alerta": "#B83200",
        "badge_padrao_bg": "#005A9E",
        "badge_padrao_fg": "#FFFFFF",
        "badge_direta_bg": "#B83200",
        "badge_direta_fg": "#FFFFFF",
    },
    "Escuro": {
        "app_bg": "#0D0D0D",
        "header_bg": "#0D0D0D",
        "sidebar_bg": "#141414",
        "sidebar_border": "#2E2E2E",
        "card_bg": "#1A1A1A",
        "card_border": "#333333",
        "card_shadow": "none",
        "input_bg": "#262626",
        "input_text": "#FFFFFF",
        "input_border": "#3D3D3D",
        "placeholder_color": "#8E8E8E",
        "label_color": "#D4D4D4",
        "text_main": "#FFFFFF",
        "text_muted": "#B3B3B3",
        "th_bg": "#1F1F1F",
        "accent_primary": "#10B981",
        "accent_construtora": "#10B981",
        "accent_alerta": "#F97316",
        "badge_padrao_bg": "#10B981",
        "badge_padrao_fg": "#000000",
        "badge_direta_bg": "#F97316",
        "badge_direta_fg": "#000000",
    },
}


def aplicar_css(paleta: dict, is_light: bool):
    color_scheme = "light" if is_light else "dark"
    st.markdown(
        f"""
        <style>
            :root {{
                color-scheme: {color_scheme};
            }}
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stMain"] {{
                background-color: {paleta["app_bg"]} !important;
                color: {paleta["text_main"]} !important;
            }}
            [data-testid="stHeader"] {{
                background-color: {paleta["header_bg"]} !important;
            }}
            [data-testid="stSidebar"],
            [data-testid="stSidebar"] > div:first-child {{
                background-color: {paleta["sidebar_bg"]} !important;
                border-right: 1px solid {paleta["sidebar_border"]} !important;
                width: 380px !important;
                min-width: 380px !important;
                max-width: 380px !important;
            }}
            [data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {{
                gap: 0.5rem !important;
            }}
            [data-testid="stSidebar"] [data-testid="stNumberInput"] input {{
                min-width: 0 !important;
            }}
            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] .stMarkdown p,
            [data-testid="stWidgetLabel"] label,
            [data-testid="stWidgetLabel"] p {{
                color: {paleta["label_color"]} !important;
                font-weight: 600 !important;
            }}
            .stTextInput input,
            .stNumberInput input,
            [data-baseweb="input"] input,
            [data-baseweb="select"] > div {{
                background-color: {paleta["input_bg"]} !important;
                color: {paleta["input_text"]} !important;
                border-color: {paleta["input_border"]} !important;
                -webkit-text-fill-color: {paleta["input_text"]} !important;
            }}
            .stTextInput input::placeholder,
            .stNumberInput input::placeholder {{
                color: {paleta["placeholder_color"]} !important;
                -webkit-text-fill-color: {paleta["placeholder_color"]} !important;
                opacity: 1 !important;
            }}
            .stNumberInput button {{
                background-color: {paleta["th_bg"]} !important;
                color: {paleta["input_text"]} !important;
                border-color: {paleta["input_border"]} !important;
            }}
            .stButton > button {{
                background-color: {paleta["input_bg"]} !important;
                color: {paleta["text_main"]} !important;
                border: 1px solid {paleta["input_border"]} !important;
                font-weight: 600 !important;
            }}
            .stButton > button:hover {{
                border-color: {paleta["accent_primary"]} !important;
                color: {paleta["accent_primary"]} !important;
            }}
            div[data-testid="stMetric"] {{
                background-color: {paleta["card_bg"]} !important;
                border: 1px solid {paleta["card_border"]} !important;
                border-radius: 6px;
                padding: 14px 16px;
                box-shadow: {paleta["card_shadow"]};
            }}
            div[data-testid="stMetric"] label,
            div[data-testid="stMetric"] [data-testid="stMetricLabel"] {{
                color: {paleta["text_muted"]} !important;
                font-size: 0.76rem !important;
                font-weight: 700 !important;
                letter-spacing: 0.03em;
            }}
            div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
                color: {paleta["text_main"]} !important;
                font-size: 1.45rem !important;
                font-weight: 700 !important;
            }}
            h1, h2, h3 {{
                color: {paleta["text_main"]} !important;
            }}
            .bloco-titulo {{
                font-size: 0.80rem;
                font-weight: 700;
                letter-spacing: 0.04em;
                margin-top: 10px;
                margin-bottom: 4px;
            }}
            .cor-primaria {{ color: {paleta["accent_primary"]} !important; }}
            .cor-construtora {{ color: {paleta["accent_construtora"]} !important; }}
            .cor-alerta {{ color: {paleta["accent_alerta"]} !important; }}
            .cor-texto {{ color: {paleta["text_main"]} !important; }}
            .subtexto-tema {{ color: {paleta["text_muted"]} !important; font-size: 0.84rem; }}
            .badge-padrao {{
                display: inline-block;
                background-color: {paleta["badge_padrao_bg"]};
                color: {paleta["badge_padrao_fg"]};
                font-weight: 700;
                font-size: 0.75rem;
                padding: 4px 10px;
                border-radius: 4px;
            }}
            .badge-direta {{
                display: inline-block;
                background-color: {paleta["badge_direta_bg"]};
                color: {paleta["badge_direta_fg"]};
                font-weight: 700;
                font-size: 0.75rem;
                padding: 4px 10px;
                border-radius: 4px;
            }}
            .hermes-card {{
                background-color: {paleta["card_bg"]};
                border: 1px solid {paleta["accent_primary"]};
                border-radius: 8px;
                padding: 14px 16px;
                margin-bottom: 12px;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def formatar_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def parse_brl(texto: str) -> float:
    if not texto or not str(texto).strip():
        return 0.0
    limpo = str(texto).replace("R$", "").replace(" ", "").replace("%", "").strip()
    if "," in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    return float(limpo)


def formatar_pct(pct: float) -> str:
    texto = f"{pct:g}".replace(".", ",")
    return f"{texto}%"


def calcular_financiamento(valor_financiar: float, taxa_anual_pct: float, prazo_meses: int) -> dict | None:
    if valor_financiar <= 0 or prazo_meses <= 0:
        return None

    i = (1.0 + (taxa_anual_pct / 100.0)) ** (1.0 / 12.0) - 1.0 if taxa_anual_pct > 0 else 0.0

    amort_sac = valor_financiar / prazo_meses
    primeira_sac = amort_sac + (valor_financiar * i)
    ultima_sac = amort_sac + (amort_sac * i)
    total_juros_sac = i * valor_financiar * (prazo_meses + 1) / 2.0
    total_pago_sac = valor_financiar + total_juros_sac

    if i > 0:
        parcela_price = valor_financiar * (i * (1.0 + i) ** prazo_meses) / (((1.0 + i) ** prazo_meses) - 1.0)
    else:
        parcela_price = valor_financiar / prazo_meses
    total_pago_price = parcela_price * prazo_meses
    total_juros_price = total_pago_price - valor_financiar

    return {
        "valor": valor_financiar,
        "taxa_anual": taxa_anual_pct,
        "taxa_mensal": i * 100.0,
        "prazo": prazo_meses,
        "sac": {
            "primeira": primeira_sac,
            "ultima": ultima_sac,
            "juros": total_juros_sac,
            "total": total_pago_sac,
        },
        "price": {
            "parcela": parcela_price,
            "juros": total_juros_price,
            "total": total_pago_price,
        },
    }


def hermes_browser_bridge(sessao_id: str, faixa: str, hermes_ativo: bool):
    """Ponte leve embutida no navegador (sem instalação local) para identificar a sessão do corretor."""
    if not hermes_ativo:
        return
    components.html(
        f"""
        <script>
            (function() {{
                const key = "hermes_session_id";
                let sid = window.sessionStorage.getItem(key);
                if (!sid) {{
                    sid = "{sessao_id}";
                    window.sessionStorage.setItem(key, sid);
                }}
                window.__HERMES_STATE__ = {{
                    sessionId: sid,
                    faixaMCMV: "{faixa}",
                    mountedAt: new Date().toISOString()
                }};
            }})();
        </script>
        """,
        height=0,
    )


def inicializar_estado():
    padroes = {
        "hermes_session_id": str(uuid.uuid4())[:8],
        "corretor_nome": "",
        "hermes_ativo": True,
        "tema_escolhido": "Claro (Windows)",
        "vgv_str": "",
        "renda_str": "",
        "num_dependentes": 0,
        "tempo_fgts_meses": 0,
        "situacao_subsidio": "Nunca obteve subsídio (Elegível)",
        "subsidio_modo": "Estimativa automática (Caixa/MCMV)",
        "subsidio_estimado_str": "0,00",
        "abater_subsidio_saldo": True,
        "teto_regiao_mcmv": 270_000.0,
        "ato_str": "500,00",
        "fgts_str": "0,00",
        "qtd_mensais": 17,
        "pct_mensais": 30.0,
        "qtd_semestrais": 0,
        "pct_semestrais": 50.0,
        "qtd_anuais": 2,
        "pct_anuais": 70.0,
        "pct_chaves": 70.0,
        "pct_pos_vgv": 10.0,
        "pct_pos_renda": 10.0,
        "qtd_pos": 60,
        "pct_incc_obra": 0.5,
        "pct_igpm_apos_pos": 0.5,
        "meses_apos_pos": 12,
        "taxa_banco_aa": 9.5,
        "prazo_financiamento": 360,
        "modalidade": "Fluxo Padrão",
        "resultado_fluxo": None,
    }
    for chave, valor in padroes.items():
        if chave not in st.session_state:
            st.session_state[chave] = valor


def restaurar_padroes():
    sess_id = st.session_state.get("hermes_session_id", str(uuid.uuid4())[:8])
    corretor = st.session_state.get("corretor_nome", "")
    st.session_state.clear()
    inicializar_estado()
    st.session_state.hermes_session_id = sess_id
    st.session_state.corretor_nome = corretor


def gerar_fluxo():
    is_direta = "Direta" in st.session_state.modalidade

    try:
        vgv = parse_brl(st.session_state.vgv_str)
        renda = parse_brl(st.session_state.renda_str)
        ato_informado = parse_brl(st.session_state.ato_str)
        fgts_informado = parse_brl(st.session_state.fgts_str)
        subsidio_manual = parse_brl(st.session_state.subsidio_estimado_str)
    except ValueError:
        st.session_state.resultado_fluxo = {
            "erro": "Verifique os valores digitados em VGV, Renda, Ato, FGTS ou Subsídio. Use números, pontos e vírgula."
        }
        return

    if vgv <= 0:
        st.session_state.resultado_fluxo = {
            "aviso": "Informe um Valor do Imóvel (VGV) válido e clique em Gerar Fluxo."
        }
        return

    if not is_direta and renda <= 0:
        st.session_state.resultado_fluxo = {
            "aviso": "Para o Fluxo Padrão, informe a Renda Bruta Familiar e clique em Gerar Fluxo."
        }
        return

    num_dep = int(st.session_state.num_dependentes)
    tempo_fgts = int(st.session_state.tempo_fgts_meses)
    situacao_sub = st.session_state.situacao_subsidio

    mcmv = avaliar_mcmv_caixa(
        vgv=vgv,
        renda_bruta=renda,
        num_dependentes=num_dep,
        tempo_fgts_meses=tempo_fgts,
        situacao_subsidio=situacao_sub,
        fgts_saldo=fgts_informado,
        teto_regiao_faixas_1_2=float(st.session_state.teto_regiao_mcmv),
    )

    if st.session_state.subsidio_modo == "Manual":
        subsidio_efetivo = max(0.0, subsidio_manual) if situacao_sub != "Já obteve subsídio anteriormente" else 0.0
    else:
        subsidio_efetivo = mcmv.subsidio_estimado

    st.session_state.subsidio_estimado_str = f"{subsidio_efetivo:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    ato_ajus = ato_informado < 500.0
    ato = max(500.0, ato_informado)
    fgts = max(0.0, fgts_informado)
    qtd_mensais = int(st.session_state.qtd_mensais)
    pct_mensais = float(st.session_state.pct_mensais)
    qtd_semestrais = int(st.session_state.qtd_semestrais)
    pct_semestrais = float(st.session_state.pct_semestrais)
    qtd_anuais = int(st.session_state.qtd_anuais)
    pct_anuais = float(st.session_state.pct_anuais)
    pct_chaves = float(st.session_state.pct_chaves)
    pct_pos_vgv = float(st.session_state.pct_pos_vgv)
    pct_pos_renda = float(st.session_state.pct_pos_renda)
    qtd_pos = max(1, int(st.session_state.qtd_pos))
    pct_incc_obra = float(st.session_state.pct_incc_obra)
    pct_igpm_apos_pos = float(st.session_state.pct_igpm_apos_pos)
    meses_apos_pos = int(st.session_state.meses_apos_pos)
    taxa_banco_aa = float(st.session_state.taxa_banco_aa)
    prazo_financiamento = int(st.session_state.prazo_financiamento)

    if not is_direta:
        parc_obra = renda * (pct_mensais / 100.0)
        total_obra = parc_obra * qtd_mensais

        fator_incc = (1.0 + (pct_incc_obra / 100.0)) ** qtd_mensais if qtd_mensais > 0 else 1.0
        total_obra_incc = total_obra * fator_incc
        acrescimo_incc = total_obra_incc - total_obra
        parc_obra_final_incc = parc_obra * fator_incc

        parc_semestral = renda * (pct_semestrais / 100.0)
        total_semestrais = parc_semestral * qtd_semestrais

        parc_anual = renda * (pct_anuais / 100.0)
        total_anuais = parc_anual * qtd_anuais

        parc_chave = renda * (pct_chaves / 100.0)
        total_chave = parc_chave

        teto_pos_renda = (renda * (pct_pos_renda / 100.0)) * qtd_pos
        teto_pos_vgv = vgv * (pct_pos_vgv / 100.0)

        if pct_pos_renda > 0 and pct_pos_vgv > 0:
            total_pos = min(teto_pos_renda, teto_pos_vgv)
            criterio_limitante = (
                f"trava de {formatar_pct(pct_pos_renda)} da renda"
                if teto_pos_renda < teto_pos_vgv
                else f"trava de {formatar_pct(pct_pos_vgv)} do VGV"
            )
        elif pct_pos_vgv > 0:
            total_pos = teto_pos_vgv
            criterio_limitante = f"regra de {formatar_pct(pct_pos_vgv)} do VGV"
        elif pct_pos_renda > 0:
            total_pos = teto_pos_renda
            criterio_limitante = f"regra de {formatar_pct(pct_pos_renda)} da renda"
        else:
            total_pos = 0.0
            criterio_limitante = "sem pós-chaves (0%)"

        parc_pos = total_pos / qtd_pos

        fator_igpm = (1.0 + (pct_igpm_apos_pos / 100.0)) ** meses_apos_pos if meses_apos_pos > 0 else 1.0
        total_apos_pos_igpm = total_pos * fator_igpm
        acrescimo_igpm = total_apos_pos_igpm - total_pos

        total_construtora = ato + total_obra + total_semestrais + total_anuais + total_chave + total_pos
        saldo_apos_construtora = max(0.0, vgv - total_construtora)
        fgts_efetivo = min(fgts, saldo_apos_construtora)
        saldo_apos_fgts = max(0.0, saldo_apos_construtora - fgts_efetivo)

        subsidio_efetivo_aplicado = min(subsidio_efetivo, saldo_apos_fgts) if st.session_state.abater_subsidio_saldo else 0.0
        saldo_financiar = max(0.0, saldo_apos_fgts - subsidio_efetivo_aplicado)

        label_pos = f"Pós-Chaves ({formatar_pct(pct_pos_vgv)} VGV / {formatar_pct(pct_pos_renda)} Renda)"

        linhas = [
            {"SÉRIE / ETAPA": "Ato (Sinal)", "QTD": "1x", "VALOR UNITÁRIO": formatar_brl(ato), "TOTAL DA SÉRIE": formatar_brl(ato)},
            {"SÉRIE / ETAPA": f"Mensais Obra ({formatar_pct(pct_mensais)} Renda)", "QTD": f"{qtd_mensais}x", "VALOR UNITÁRIO": formatar_brl(parc_obra), "TOTAL DA SÉRIE": formatar_brl(total_obra)},
            {"SÉRIE / ETAPA": f"Projeção INCC Obra ({formatar_pct(pct_incc_obra)} a.m. em {qtd_mensais}m)", "QTD": f"{qtd_mensais}m", "VALOR UNITÁRIO": formatar_brl(parc_obra_final_incc), "TOTAL DA SÉRIE": formatar_brl(acrescimo_incc)},
            {"SÉRIE / ETAPA": f"Semestrais / Balões ({formatar_pct(pct_semestrais)} Renda)", "QTD": f"{qtd_semestrais}x", "VALOR UNITÁRIO": formatar_brl(parc_semestral), "TOTAL DA SÉRIE": formatar_brl(total_semestrais)},
            {"SÉRIE / ETAPA": f"Anuais ({formatar_pct(pct_anuais)} Renda)", "QTD": f"{qtd_anuais}x", "VALOR UNITÁRIO": formatar_brl(parc_anual), "TOTAL DA SÉRIE": formatar_brl(total_anuais)},
            {"SÉRIE / ETAPA": f"Parcela Única Chaves ({formatar_pct(pct_chaves)} Renda)", "QTD": "1x", "VALOR UNITÁRIO": formatar_brl(parc_chave), "TOTAL DA SÉRIE": formatar_brl(total_chave)},
            {"SÉRIE / ETAPA": label_pos, "QTD": f"{qtd_pos}x", "VALOR UNITÁRIO": formatar_brl(parc_pos), "TOTAL DA SÉRIE": formatar_brl(total_pos)},
            {"SÉRIE / ETAPA": f"Projeção IGPM Após Pós-Chaves ({formatar_pct(pct_igpm_apos_pos)} a.m. por {meses_apos_pos}m)", "QTD": f"{meses_apos_pos}m", "VALOR UNITÁRIO": formatar_brl(total_apos_pos_igpm), "TOTAL DA SÉRIE": formatar_brl(acrescimo_igpm)},
            {"SÉRIE / ETAPA": "FGTS (Abatimento do Saldo)", "QTD": "1x", "VALOR UNITÁRIO": formatar_brl(fgts_efetivo), "TOTAL DA SÉRIE": formatar_brl(fgts_efetivo)},
            {"SÉRIE / ETAPA": "Subsídio Estimado MCMV (Abatimento)", "QTD": "1x", "VALOR UNITÁRIO": formatar_brl(subsidio_efetivo_aplicado), "TOTAL DA SÉRIE": formatar_brl(subsidio_efetivo_aplicado)},
            {"SÉRIE / ETAPA": "Saldo Financiamento Bancário", "QTD": "1x", "VALOR UNITÁRIO": formatar_brl(saldo_financiar), "TOTAL DA SÉRIE": formatar_brl(saldo_financiar)},
        ]

        perc_construtora = (total_construtora / vgv) * 100
        ato_nota = " (ajustado ao mínimo de R$ 500,00)" if ato_ajus else ""
        fgts_nota = " (limitado ao saldo restante)" if fgts > saldo_apos_construtora else ""
        obs = (
            f"Ato: {formatar_brl(ato)}{ato_nota} | Mensais: {qtd_mensais}x de {formatar_brl(parc_obra)} ({formatar_pct(pct_mensais)} renda) | "
            f"Semestrais: {qtd_semestrais}x de {formatar_brl(parc_semestral)} ({formatar_pct(pct_semestrais)} renda) | "
            f"INCC Obra ({formatar_pct(pct_incc_obra)} a.m.): +{formatar_brl(acrescimo_incc)} estimado | "
            f"Anuais: {qtd_anuais}x de {formatar_brl(parc_anual)} ({formatar_pct(pct_anuais)} renda) | "
            f"Chaves: {formatar_brl(parc_chave)} ({formatar_pct(pct_chaves)} renda) | "
            f"Pós-Chaves ({qtd_pos}x) por {criterio_limitante} | "
            f"FGTS: {formatar_brl(fgts_efetivo)}{fgts_nota} | Subsídio MCMV: {formatar_brl(subsidio_efetivo_aplicado)} | "
            f"Série construtora base: {perc_construtora:.1f}% do VGV."
        )

        sim_financiamento = calcular_financiamento(saldo_financiar, taxa_banco_aa, prazo_financiamento)

        sugestoes = hermes_sugestoes({
            "vgv": vgv,
            "renda": renda,
            "num_dependentes": num_dep,
            "tempo_fgts_meses": tempo_fgts,
            "fgts_saldo": fgts,
            "situacao_subsidio": situacao_sub,
            "subsidio_efetivo": subsidio_efetivo,
            "parc_obra": parc_obra,
            "saldo_financiar": saldo_financiar,
            "mcmv": mcmv,
            "is_direta": False,
        })

        st.session_state.resultado_fluxo = {
            "is_direta": False,
            "m1": formatar_brl(total_construtora),
            "m2": formatar_brl(saldo_financiar),
            "m3": formatar_brl(parc_obra),
            "linhas": linhas,
            "obs": obs,
            "alerta": None,
            "financiamento": sim_financiamento,
            "mcmv": mcmv,
            "subsidio_efetivo": subsidio_efetivo,
            "hermes": sugestoes,
        }

    else:
        total_pre = vgv * 0.35
        total_pos = vgv * 0.65

        if ato >= total_pre:
            ato_efetivo = total_pre
            parc_obra = 0.0
            total_obra = 0.0
        else:
            ato_efetivo = ato
            total_obra = total_pre - ato_efetivo
            parc_obra = total_obra / 17

        fator_incc = (1.0 + (pct_incc_obra / 100.0)) ** 17
        total_obra_incc = total_obra * fator_incc
        acrescimo_incc = total_obra_incc - total_obra
        parc_obra_final_incc = parc_obra * fator_incc

        parc_pos_48 = total_pos / 48

        fator_igpm = (1.0 + (pct_igpm_apos_pos / 100.0)) ** meses_apos_pos if meses_apos_pos > 0 else 1.0
        total_apos_pos_igpm = total_pos * fator_igpm
        acrescimo_igpm = total_apos_pos_igpm - total_pos

        linhas = [
            {"SÉRIE / ETAPA": "Ato (Composição 35% Pré)", "QTD": "1x", "VALOR UNITÁRIO": formatar_brl(ato_efetivo), "TOTAL DA SÉRIE": formatar_brl(ato_efetivo)},
            {"SÉRIE / ETAPA": "Mensais Obra (Saldo 35% Pré)", "QTD": "17x", "VALOR UNITÁRIO": formatar_brl(parc_obra), "TOTAL DA SÉRIE": formatar_brl(total_obra)},
            {"SÉRIE / ETAPA": f"Projeção INCC Obra ({formatar_pct(pct_incc_obra)} a.m. em 17m)", "QTD": "17m", "VALOR UNITÁRIO": formatar_brl(parc_obra_final_incc), "TOTAL DA SÉRIE": formatar_brl(acrescimo_incc)},
            {"SÉRIE / ETAPA": "Pós-Chaves Tabela Direta (65% VGV)", "QTD": "48x", "VALOR UNITÁRIO": formatar_brl(parc_pos_48), "TOTAL DA SÉRIE": formatar_brl(total_pos)},
            {"SÉRIE / ETAPA": f"Projeção IGPM Após Pós-Chaves ({formatar_pct(pct_igpm_apos_pos)} a.m. por {meses_apos_pos}m)", "QTD": f"{meses_apos_pos}m", "VALOR UNITÁRIO": formatar_brl(total_apos_pos_igpm), "TOTAL DA SÉRIE": formatar_brl(acrescimo_igpm)},
        ]

        alerta = None
        if renda > 0 and parc_obra > (renda * 0.35):
            alerta = f"Atenção: parcela mensal da obra excede 35% da renda informada ({formatar_brl(renda * 0.35)})."

        obs = (
            f"Tabela Direta: 35% Pré-Chaves ({formatar_brl(total_pre)}) + "
            f"65% Pós-Chaves em 48x ({formatar_brl(total_pos)}) | "
            f"INCC Obra ({formatar_pct(pct_incc_obra)} a.m.): +{formatar_brl(acrescimo_incc)} estimado | "
            f"IGPM Pós-Chaves ({formatar_pct(pct_igpm_apos_pos)} a.m. em {meses_apos_pos}m): +{formatar_brl(acrescimo_igpm)} estimado."
        )

        sugestoes = hermes_sugestoes({
            "vgv": vgv,
            "renda": renda,
            "num_dependentes": num_dep,
            "tempo_fgts_meses": tempo_fgts,
            "fgts_saldo": fgts,
            "situacao_subsidio": situacao_sub,
            "subsidio_efetivo": subsidio_efetivo,
            "parc_obra": parc_obra,
            "saldo_financiar": 0.0,
            "mcmv": mcmv,
            "is_direta": True,
        })

        st.session_state.resultado_fluxo = {
            "is_direta": True,
            "m1": formatar_brl(vgv),
            "m2": "R$ 0,00 (Direto)",
            "m3": formatar_brl(parc_obra),
            "linhas": linhas,
            "obs": obs,
            "alerta": alerta,
            "financiamento": None,
            "mcmv": mcmv,
            "subsidio_efetivo": subsidio_efetivo,
            "hermes": sugestoes,
        }


def main():
    inicializar_estado()

    with st.sidebar:
        st.radio(
            "Tema Visual",
            options=["Claro (Windows)", "Escuro"],
            horizontal=True,
            key="tema_escolhido",
        )
        tema_atual = st.session_state.tema_escolhido
        paleta = TEMAS[tema_atual]
        aplicar_css(paleta, is_light=(tema_atual == "Claro (Windows)"))

        st.markdown("<div class='bloco-titulo cor-primaria'>HERMES (SESSÃO DO CORRETOR)</div>", unsafe_allow_html=True)
        st.text_input("Corretor (opcional)", key="corretor_nome", placeholder="Ex: João Silva")
        st.checkbox("Ativar HERMES no navegador", key="hermes_ativo")

        st.markdown("<div class='bloco-titulo cor-primaria'>PARÂMETROS DA PROPOSTA</div>", unsafe_allow_html=True)
        st.markdown("<div class='subtexto-tema'>Use vírgula para centavos (ex.: 260.000,00).</div>", unsafe_allow_html=True)
        st.markdown("---")

        st.text_input("Valor do Imóvel (VGV)", key="vgv_str", placeholder="Ex: 260.000,00")
        st.text_input("Renda Bruta Familiar", key="renda_str", placeholder="Ex: 4.500,00")

        c_d1, c_d2 = st.columns(2)
        with c_d1:
            st.number_input("Nº de Dependentes", min_value=0, step=1, key="num_dependentes")
        with c_d2:
            st.number_input("Tempo FGTS (meses)", min_value=0, step=6, key="tempo_fgts_meses")

        st.selectbox(
            "Situação de Subsídio MCMV",
            options=[
                "Nunca obteve subsídio (Elegível)",
                "Já obteve subsídio anteriormente",
                "Em análise / Não informado",
            ],
            key="situacao_subsidio",
        )
        st.radio(
            "Valor Estimado do Subsídio MCMV",
            options=["Estimativa automática (Caixa/MCMV)", "Manual"],
            key="subsidio_modo",
        )
        st.text_input("Subsídio Estimado MCMV (R$)", key="subsidio_estimado_str", placeholder="0,00")
        st.checkbox("Abater subsídio estimado do saldo a financiar", key="abater_subsidio_saldo")
        st.number_input("Teto Ref. Região Faixas 1 e 2 (R$)", min_value=150000.0, step=5000.0, key="teto_regiao_mcmv")

        st.text_input("Valor do Ato (Mínimo R$ 500,00)", key="ato_str", placeholder="500,00")
        st.text_input("FGTS para Abatimento (R$)", key="fgts_str", placeholder="Ex: 25.000,00")

        is_direta = "Direta" in st.session_state.modalidade

        st.markdown("<div class='bloco-titulo cor-construtora'>MENSAIS OBRA (MANUAL)</div>", unsafe_allow_html=True)
        c_m1, c_m2 = st.columns(2)
        with c_m1:
            st.number_input("Qtd Parcelas", min_value=0, step=1, key="qtd_mensais", disabled=is_direta)
        with c_m2:
            st.number_input("% da Renda (Mensal)", min_value=0.0, step=1.0, format="%.1f", key="pct_mensais", disabled=is_direta)

        st.markdown("<div class='bloco-titulo cor-alerta'>SEMESTRAIS / BALÕES (MANUAL)</div>", unsafe_allow_html=True)
        c_s1, c_s2 = st.columns(2)
        with c_s1:
            st.number_input("Qtd Semestrais", min_value=0, step=1, key="qtd_semestrais", disabled=is_direta)
        with c_s2:
            st.number_input("% da Renda (Semestral)", min_value=0.0, step=1.0, format="%.1f", key="pct_semestrais", disabled=is_direta)

        st.markdown("<div class='bloco-titulo cor-alerta'>ANUAIS (MANUAL)</div>", unsafe_allow_html=True)
        c_a1, c_a2 = st.columns(2)
        with c_a1:
            st.number_input("Qtd Anuais", min_value=0, step=1, key="qtd_anuais", disabled=is_direta)
        with c_a2:
            st.number_input("% da Renda (Anual)", min_value=0.0, step=1.0, format="%.1f", key="pct_anuais", disabled=is_direta)

        st.markdown("<div class='bloco-titulo cor-primaria'>CHAVES (MANUAL)</div>", unsafe_allow_html=True)
        st.number_input("% da Renda (Chaves)", min_value=0.0, step=5.0, format="%.1f", key="pct_chaves", disabled=is_direta)

        st.markdown("<div class='bloco-titulo cor-texto'>PÓS-CHAVES POR PROJETO (MANUAL)</div>", unsafe_allow_html=True)
        c_p1, c_p2 = st.columns(2)
        with c_p1:
            st.number_input("% do VGV (Pós)", min_value=0.0, step=1.0, format="%.1f", key="pct_pos_vgv", disabled=is_direta)
        with c_p2:
            st.number_input("% da Renda (Pós)", min_value=0.0, step=1.0, format="%.1f", key="pct_pos_renda", disabled=is_direta)
        st.number_input("Qtd Parcelas Pós-Chaves", min_value=1, step=1, key="qtd_pos", disabled=is_direta)

        st.markdown("<div class='bloco-titulo cor-construtora'>PROJEÇÃO INCC OBRA (MANUAL)</div>", unsafe_allow_html=True)
        st.number_input("% INCC Estimado Obra (a.m.)", min_value=0.0, step=0.1, format="%.2f", key="pct_incc_obra")

        st.markdown("<div class='bloco-titulo cor-alerta'>PROJEÇÃO IGPM APÓS PÓS-CHAVES (MANUAL)</div>", unsafe_allow_html=True)
        c_i1, c_i2 = st.columns(2)
        with c_i1:
            st.number_input("% IGPM Estimado (a.m.)", min_value=0.0, step=0.1, format="%.2f", key="pct_igpm_apos_pos")
        with c_i2:
            st.number_input("Meses Após Pós", min_value=0, step=1, key="meses_apos_pos")

        st.markdown("<div class='bloco-titulo cor-primaria'>FINANCIAMENTO BANCÁRIO (SAC / PRICE)</div>", unsafe_allow_html=True)
        c_f1, c_f2 = st.columns(2)
        with c_f1:
            st.number_input("Taxa Banco (% a.a.)", min_value=0.0, step=0.1, format="%.2f", key="taxa_banco_aa", disabled=is_direta)
        with c_f2:
            st.number_input("Prazo (Meses)", min_value=1, max_value=420, step=12, key="prazo_financiamento", disabled=is_direta)

        st.markdown("<div class='bloco-titulo cor-texto'>MODALIDADE</div>", unsafe_allow_html=True)
        st.radio("Modalidade de Pagamento", ["Fluxo Padrão", "Tabela Direta (35/65)"], key="modalidade")

        st.markdown("---")
        st.button("Gerar Fluxo", on_click=gerar_fluxo, type="primary", use_container_width=True)
        st.button("Limpar / Restaurar Padrões", on_click=restaurar_padroes, use_container_width=True)

    tema_atual = st.session_state.get("tema_escolhido", "Claro (Windows)")
    paleta = TEMAS[tema_atual]
    aplicar_css(paleta, is_light=(tema_atual == "Claro (Windows)"))
    is_direta = "Direta" in st.session_state.modalidade

    col_tit, col_badge = st.columns([4, 1])
    with col_tit:
        st.markdown("## Simulador de Fluxo de Pagamento")
    with col_badge:
        st.markdown("<br>", unsafe_allow_html=True)
        if is_direta:
            st.markdown("<div style='text-align:right;'><span class='badge-direta'>TABELA DIRETA 35/65</span></div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='text-align:right;'><span class='badge-padrao'>FLUXO PADRÃO</span></div>", unsafe_allow_html=True)

    res = st.session_state.resultado_fluxo
    faixa_atual = res["mcmv"].faixa if (res and res.get("mcmv")) else "Pendente"
    hermes_browser_bridge(
        sessao_id=st.session_state.hermes_session_id,
        faixa=faixa_atual,
        hermes_ativo=bool(st.session_state.hermes_ativo),
    )

    if not res:
        m1, m2, m3 = st.columns(3)
        m1.metric("TOTAL CONSTRUTORA", "R$ 0,00")
        m2.metric("SALDO A FINANCIAR", "R$ 0,00")
        m3.metric("PARCELA MENSAL OBRA", "R$ 0,00")
        st.info("Preencha os dados na barra lateral e clique em **Gerar Fluxo**.")
        return

    if "erro" in res:
        st.error(res["erro"])
        return

    if "aviso" in res:
        st.warning(res["aviso"])
        return

    m1, m2, m3 = st.columns(3)
    m1.metric("TOTAL CONSTRUTORA", res["m1"])
    m2.metric("SALDO A FINANCIAR", res["m2"])
    m3.metric("PARCELA MENSAL OBRA", res["m3"])

    mcmv = res.get("mcmv")
    if mcmv:
        st.markdown("---")
        st.markdown("### Enquadramento CAIXA / Minha Casa, Minha Vida (Referência 2026)")
        e1, e2, e3, e4 = st.columns(4)
        e1.metric("FAIXA MCMV", mcmv.faixa)
        e2.metric("SUBSÍDIO ESTIMADO", formatar_brl(res.get("subsidio_efetivo", 0.0)))
        e3.metric("FGTS (36 MESES)", "Apto" if mcmv.fgts_apto_3anos else "Não apto")
        e4.metric("TAXA REF. CAIXA", f"{mcmv.taxa_ref_aa:.2f}% a.a." if mcmv.taxa_ref_aa else "—")
        for motivo in mcmv.motivos_restricao:
            st.caption(f"⚠️ {motivo}")

    df_fluxo = pd.DataFrame(res["linhas"])
    st.dataframe(
        df_fluxo,
        use_container_width=True,
        hide_index=True,
        column_config={
            "SÉRIE / ETAPA": st.column_config.TextColumn("SÉRIE / ETAPA", width="large"),
            "QTD": st.column_config.TextColumn("QTD", width="small"),
            "VALOR UNITÁRIO": st.column_config.TextColumn("VALOR UNITÁRIO", width="medium"),
            "TOTAL DA SÉRIE": st.column_config.TextColumn("TOTAL DA SÉRIE", width="medium"),
        },
    )

    st.caption(res["obs"])
    if res.get("alerta"):
        st.warning(res["alerta"])

    if st.session_state.hermes_ativo and res.get("hermes"):
        st.markdown("---")
        corretor_label = st.session_state.corretor_nome.strip() or f"Sessão {st.session_state.hermes_session_id}"
        st.markdown(f"### 🤖 HERMES — Sugestões de Enquadramento e Fluxo ({corretor_label})")
        for item in res["hermes"]:
            st.markdown(
                f"<div class='hermes-card'><strong>[{item['tipo']}]</strong> {item['acao']}</div>",
                unsafe_allow_html=True,
            )

    fin = res.get("financiamento")
    if fin:
        st.markdown("---")
        st.markdown("### Simulação de Financiamento Bancário (SAC vs PRICE)")
        st.caption(
            f"Valor financiado (após FGTS e subsídio aplicado): **{formatar_brl(fin['valor'])}** | "
            f"Taxa do banco: **{formatar_pct(round(fin['taxa_anual'], 2))} a.a.** "
            f"(~{formatar_pct(round(fin['taxa_mensal'], 4))} a.m.) | "
            f"Prazo: **{fin['prazo']} meses**"
        )

        col_sac, col_price = st.columns(2)
        with col_sac:
            st.markdown("#### Tabela SAC (Parcelas Decrescentes)")
            s1, s2 = st.columns(2)
            s1.metric("1ª PARCELA (SAC)", formatar_brl(fin["sac"]["primeira"]))
            s2.metric("ÚLTIMA PARCELA (SAC)", formatar_brl(fin["sac"]["ultima"]))
            s3, s4 = st.columns(2)
            s3.metric("TOTAL DE JUROS", formatar_brl(fin["sac"]["juros"]))
            s4.metric("TOTAL PAGO", formatar_brl(fin["sac"]["total"]))

        with col_price:
            st.markdown("#### Tabela PRICE (Parcelas Fixas)")
            p1, p2 = st.columns(2)
            p1.metric("PARCELA FIXA (PRICE)", formatar_brl(fin["price"]["parcela"]))
            p2.metric("DIFERENÇA vs 1ª SAC", formatar_brl(fin["price"]["parcela"] - fin["sac"]["primeira"]))
            p3, p4 = st.columns(2)
            p3.metric("TOTAL DE JUROS", formatar_brl(fin["price"]["juros"]))
            p4.metric("TOTAL PAGO", formatar_brl(fin["price"]["total"]))


if __name__ == "__main__":
    main()