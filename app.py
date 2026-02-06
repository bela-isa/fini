
# app.py
from __future__ import annotations

import io
import logging
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
import streamlit as st


# =====================================
# BANCO INTERNO (COLADO EM TEXTO PURO)
# =====================================

BANCO_INTERNO_TEXTO = r"""
REGIÃO RJ:
CPF Usuário*	CPF Superior*	Nome do Usuário*	Código Externo	Perfil*
178.886.407-70	15659632700	ARJBX.A02 ALESSON RAFAEL GAMA DA SILVA	305	VENDEDOR BRONZE
057.610.737-90	15659632700	ARJBX.ATD MAX ANDERSON DUA DE OLIVEIRA	308	VENDEDOR BRONZE
081.984.007-61	15659632700	ARJBX.ATD MARIANE PINHEIRO GUEDES SANTOS	309	VENDEDOR BRONZE
174.709.577-07	072.813.897-28	ARJZN.ATD AMANDA SOARES BARROS	312	VENDEDOR BRONZE
603.596.764-72	15659632700	ARJBX.ATD PATRICIA CHAGAS DOS SANTOS	313	VENDEDOR BRONZE
127.538.467-66	15659632700	ARJBX.SUP GREICE ELLEN BITTENCOURT	314	VENDEDOR BRONZE
114.659.417-89	027.179.887-42	LEANDRO DANIEL DA SILVA SANTOS DE OLIVEIRA	373	VENDEDOR BRONZE
011.713.397-39	033.868.237-69	ARJSM1.A01 EDUARDO GOMES PEIXOTO	516	VENDEDOR BRONZE
095.757.597-10	033.868.237-69	ARJSM1.A01 FERNANDA OLIVEIRA DOS SANTOS	534	VENDEDOR BRONZE
058.951.567-54	027.179.887-42	ARJM1.A01 TAMIRES DO NASCIMENTO SILVA	541	VENDEDOR BRONZE
113.772.617-27	033.868.237-69	ARJSM1.A01 ROSIVANE SOUSA SANTOS	551	VENDEDOR BRONZE
021.555.317-96	027.179.887-42	ARJM1.A01 RENATO BERNARDO CORREA	559	VENDEDOR BRONZE
079.655.927-97	15980285709	ARJ.GER ALLAN LEITE GARCIA	562	GERENTE
020.761.497-08	15659632700	ARJKA.A05 JOSE CARLOS VIEIRA DA SILVA	579	VENDEDOR BRONZE
095.255.907-20	033.868.237-69	ARJSM1.A01 VALDEMIRO JOSE DE OLIVEIRA JR	597	VENDEDOR BRONZE
010.353.167-06	027.179.887-42	ARJM1.A01 CLAUDIO CESAR FERNANDES PRATA	630	VENDEDOR BRONZE
039.352.927-40	033.868.237-69	ARJSM1.A01 ACIR VIEIRA JUNIOR	676	VENDEDOR BRONZE
080.182.237-85	027.179.887-42	ARJM1.A01 EDUARDO MARQUES DA COSTA	679	VENDEDOR BRONZE
033.868.237-69	079.655.927-97	ARJSM1.SUP ANDRE DIAS MOREIRA	705	SUPERVISOR
147.970.717-10	072.813.897-28	ARJZO.ATD JOAO MARLON DA SILVA MONTEIRO	711	VENDEDOR BRONZE
030.027.147-63	075.858.417-28	ARJBX.ATD ILVANIA MARIA ARAUJO VALE GOME	729	VENDEDOR BRONZE
054.122.737-85	15659632700	ARJKA.A07 MONICA DE QUEIROZ GOMES	732	VENDEDOR BRONZE
695.081.197-72	072.813.897-28	ARJZN.ATD WANDERLEY JOSE DE LIMA	746	VENDEDOR BRONZE
874.130.437-34	027.179.887-42	ARJM1.A01 PEDRO PAULO DE AZEVEDO	786	VENDEDOR BRONZE
081.739.477-08	027.179.887-42	ARJM1.A01 ADRIANO DA SILVA PINTO	788	VENDEDOR BRONZE
072.673.167-60	027.179.887-42	ARJM1.A01 MARCELO DE PAULA LIMA SCHIAPPA	797	VENDEDOR BRONZE
072.813.897-28	079.655.927-97	ARJZN.SUP ANDRE LUIZ DA SILVA MACHADO	879	SUPERVISOR
085.550.627-05	033.868.237-69	ARJSM1.A01 PATRICIA DA SILVA	887	VENDEDOR BRONZE
550.475.057-15	027.179.887-42	ARJM1.A01 LUCIA MARIA DA SILVA	905	VENDEDOR BRONZE
035.665.707-88	033.868.237-69	ARJSM1.A01 PATRICIA SILVA DA ROCHA	906	VENDEDOR BRONZE
135.150.147-05	033.868.237-69	ARJSM1.A01 HEBER KLEM ARIMATHEA	915	VENDEDOR BRONZE
624.586.127-68	072.813.897-28	ARJZO.ATD MIGUEL ANTONIO LOUREIRO	933	VENDEDOR BRONZE
161.519.987-07	033.868.237-69	ARJBX.A02 IAGO LOPES GOMES VIEIRA	942	VENDEDOR BRONZE
097.318.077-30	033.868.237-69	ARJSM1.A01 LIVIA DOS SANTOS SOARES RANG	968	VENDEDOR BRONZE
161.610.837-10	075.858.417-28	ARJBX.ATD GABRIEL LOHAN MARTINS DE FARIA	972	VENDEDOR BRONZE
156.596.327-00	079.655.927-97	ARJKA.SUP BRENO CHAVES	992	SUPERVISOR
158.278.007-24	075.858.417-28	ARJBX.ATD RAYANE ESTRELLA FERREIRA DA SI	993	VENDEDOR BRONZE
133.318.467-08	072.813.897-28	ARJZO.ATD ANASTACIA BIANCA SILVA DE MEDE	994	VENDEDOR BRONZE
110.517.887-06	072.813.897-28	ARJZO.ATD CRISTIANE CARNEIRO V CARDOSO	996	VENDEDOR BRONZE
104.059.817-08	072.813.897-28	ARJZN.ATD DANIEL MOURA DA CONCEIÇÃO	997	VENDEDOR BRONZE
075.258.207-08	072.813.897-28	ARJZN.ATD RODRIGO BARROS DE MORAES	998	VENDEDOR BRONZE
027.179.887-42	079.655.927-97	ARJM1.SUP UBERLANDO CERQUEIRA JUNIOR	999	SUPERVISOR
196.441.767-82	036.654.287-77	AGATHA RAFAELLY DA SILVA GONÇALVES	10156	Promotor
117.209.287-70	036.654.287-77	ALAN GONÇALVES	10198	Promotor
042.935.197-69	036.654.287-77	ANDREA DE PAULA PAIVA	1671	Promotor
075.879.207-73	036.654.287-77	ARGEU PEREIRA DA SILVA	10226	Promotor
029.096.952-20	036.654.287-77	ARILENE CASTRO DA ROSA	10188	Promotor
115.581.857-12	036.654.287-77	CARINE RODRIGUES DA SILVA	10207	Promotor
135.804.257-81	036.654.287-77	CARLOS ALBERTO DAS CHAGAS WENCESLAU	10157	Promotor
055.362.467-98	036.654.287-77	CIBELE BATISTA DA SILVA	10171	Promotor
119.969.957-82	036.654.287-77	CINTIA ALVES DOS SANTOS	10186	Promotor
115.841.827-25	036.654.287-77	DAMIANA MARA NOVAES	10187	Promotor
087.583.407-85	036.654.287-77	DANIEL DE LIMA MENDES	10132	Promotor
177.766.187-05	036.654.287-77	DIEGO VASCONCELLOS DA SILVA	10227	Promotor
080.822.707-64	036.654.287-77	EDUARDO G. MACHADO	10103	Promotor
084.867.297-69	036.654.287-77	ERICA DE LIMA FERREIRA	10176	Promotor
157.593.057-94	033.845.987-17	FELIPE ADRIEL BARRETO DA SILVA	10225	Promotor
114.460.447-85	033.845.987-17	GABRIEL KING DA SILVA	10136	Promotor
139.894.497-10	033.845.987-17	GISELE SANTOS SUMAR	10158	Promotor
156.846.597-13	033.845.987-17	GLÓRIA VITÓRIA SANTOS DOMINGOS	10200	Promotor
184.114.777-03	033.845.987-17	IRAN TAVARES DA SILVA	10175	Promotor
155.234.717-63	033.845.987-17	ISAC VINICIUS ARCANJO DA SILVA	10214	Promotor
193.622.947-10	033.845.987-17	LORENA DE MEDEIROS DOS SANTOS	10172	Promotor
176.394.117-50	033.845.987-17	LUCAS SALES LOPES	10205	Promotor
176.214.577-40	033.845.987-17	MAYCON MELO PIO DA COSTA	10215	Promotor
180.179.507-05	033.845.987-17	MONIQUE OZENIO DA SILVA	10092	Promotor
020.603.756-22	033.845.987-17	RAFAEL PIACESI FONSECA CORRÊA	10217	Promotor
055.912.427-90	033.845.987-17	RICARDO DA SILVA LIMA	10139	Promotor
023.444.353-79	033.845.987-17	RONALRIA LIUDIAN SILVA DOS SANTOS	10216	Promotor
148.705.217-09	033.845.987-17	STELLA CRISTINA DE JESUS DA COSTA	10180	Promotor
034.313.844-12	033.845.987-17	TIAGO WEDLEY DE LIMA CHAVES	10096	Promotor
198.600.067-25	033.845.987-17	DANIEL DO NASCIMENTO RIBEIRO	10196	Promotor
036.654.287-77	15980285709	FLAVIO DE CARVALHO PINTO	10184	Coord. Merch
033.845.987-17	15980285709	ROBERT WILLIAM DIAS	10182	Coord. Merch


REGIÃO SUL:
CPF Usuário*	CPF Superior*	Nome do Usuário*	Código Externo	Perfil*
169.681.887-75	122.236.987-78	ASUKA.ATD LUCAS DA CONCEIÇÃO SILVA	5083	VENDEDOR BRONZE
131.266.397-98	125.790.617-89	ASUCS.ATD PABLO SIQUEIRA DE OLIVEIRA	5084	VENDEDOR BRONZE
106.675.787-90	122.236.987-78	ASUKA.A04 TIAGO ALVES MACHADO	5085	VENDEDOR BRONZE
108.113.327-99	055.184.997-52	ASUCV.ATD VANEZA CRISTINA ZAUZZA SILVA	5087	VENDEDOR BRONZE
073.373.547-97	102.449.167-64	ASUSO.ATD SERGIO NUNES CLARO	5088	VENDEDOR BRONZE
007.475.227-82	125.790.617-89	ASUCS.ATD LEILA DE SOUZA CABRAL	5089	VENDEDOR BRONZE
148.777.727-23	102.449.167-64	ASUSO.ATD MATHEUS ABITIS GONÇALVES COELH	5090	VENDEDOR BRONZE
119.959.117-39	055.184.997-52	ASUCV.ATD LUIS EDUARDO DE LIMA SOUZA	5091	VENDEDOR BRONZE
933.486.063-49	102.449.167-64	ASUSO.ATD JOSIMAR LUCENA PEREIRA	5092	VENDEDOR BRONZE
032.953.737-79	125.790.617-89	ASUCS.ATD TANIA MARA MESQUITA FERREIRA	5093	VENDEDOR BRONZE
122.236.987-78	096.020.397-44	ASUKA.SUP LEIDIANA MOREIRA GOMES	5094	SUPERVISOR
027.189.197-10	055.184.997-52	ASUCV.ATD ALEX SANDER VIEIRA DIAS	5096	VENDEDOR BRONZE
102.449.167-64	096.020.397-44	ASUSO.SUP GUILHERME PEREIRA FELIPPE	5097	SUPERVISOR
096.020.397-44	15980285709	ASU.GER WILLIAM DE ALMEIDA COSTA	5099	GERENTE
135.108.217-50	122.236.987-78	ASUKA.ATD JONATAS ARAUJO DE CONCEIÇÃO	5106	VENDEDOR BRONZE
125.999.507-08	122.236.987-78	ASUKA.A01 GILMARA SANTOS FERREIRA	5113	VENDEDOR BRONZE
075.039.967-81	125.790.617-89	ASUCS.A04 CARLA FABIANA RIBEIRO PASSOS	5115	VENDEDOR BRONZE
148.640.267-42	102.449.167-64	ASUSO.ATD WILIAN GONÇALVES NOGUEIRA JUST	804	VENDEDOR BRONZE
065.476.556-10	102.449.167-64	ASUSO.ATD LUCIANA RIBEIRO ALVES	805	VENDEDOR BRONZE
100.013.807-02	102.449.167-64	ASUSO.ATD VANNESSA ALZIMARA DIAS FERNAND	820	VENDEDOR BRONZE
071.814.317-57	055.184.997-52	ASUCV.ATD MARCIA DA SILVA CARDOSO	824	VENDEDOR BRONZE
035.861.517-80	102.449.167-64	ASUSO.ATD ADRIANO LUIZ ALVES FERREIRA	827	VENDEDOR BRONZE
151.207.927-82	102.449.167-64	ASUSO.ATD KETLIN CRISTINE DE SOUZA SILVA	828	VENDEDOR BRONZE
125.790.617-89	096.020.397-44	ASUCS.SUP DEBORA DOS SANTOS OLIVEIRA	830	SUPERVISOR
104.603.047-71	125.790.617-89	ASUCS.ATD PAULO HENRIQUE OLIVEIRA	840	VENDEDOR BRONZE
856.341.317-15	055.184.997-52	ASUCV.ATD ALEXANDRE RODRIGUES	842	VENDEDOR BRONZE
115.543.707-10	055.184.997-52	ASUCV.ATD LEIDIANE ALVES DA SILVA	846	VENDEDOR BRONZE
129.078.577-54	055.184.997-52	ASUCV.ATD VAGO JOAO BATISTA DA SILVA JR	889	VENDEDOR BRONZE
055.184.997-52	096.020.397-44	ASUCV.SUP ALINE SANTOS REIS	907	SUPERVISOR
139.283.907-67	125.790.617-89	ASUCS.ATD ULIARA NOGUEIRA BORGES	910	VENDEDOR BRONZE


REGIÃO LAGOS:
CPF Usuário*	CPF Superior*	Nome do Usuário*	Código Externo	Perfil*
127.491.377-21	12268115747	ANITKA1.A01 THIAGO TOMAZ	3008	VENDEDOR BRONZE
103.524.237-06	60123389100	ANITM1.ATD BRUNA APARECIDA COR S SOUSA	3009	VENDEDOR BRONZE
143.660.357-90	60123389100	ANITM1.A01 RENAN DE ARAUJO COSTA	3010	VENDEDOR BRONZE
012.697.837-93	60123389100	ANITM1.ATD MARCIO COSTA DOS SANTOS	3017	VENDEDOR BRONZE
037.193.707-80	60123389100	ANITM1.ATD JORGE LEONARDO RODRIG SOUZA	3018	VENDEDOR BRONZE
099.763.197-03	15980285709	ANIT.GER IGOR DE REZENDE ACIOLI CARNEIRO	3067	GERENTE
092.040.667-09	60123389100	ANITM1.SUP JEFFERSON LUIZ OLIVEIRA	3071	VENDEDOR BRONZE
601.233.891-00	09976319703	ANITKA1.SUP VANDIR ALCANTARA QUINHONEZ	3072	SUPERVISOR
098.433.407-60	12268115747	ANITKA1.A01 ALEX CRISTINO SILVA	3075	VENDEDOR BRONZE
075.392.357-21	12268115747	ANITKA1.A01 MARCELO ROMUALDO DE CARVALHO	3077	VENDEDOR BRONZE
086.275.477-18	60123389100	ANITKA1.A01 MARCIA ALCANTARA DE CARVALHO	3079	VENDEDOR BRONZE
099.700.317-08	60123389100	ANITKA1.A01 DENISE BERNABE AMAR DA SILVA	3080	VENDEDOR BRONZE
104.866.797-99	60123389100	ANITKA1.A01 MICHELLE MENDONÇA DA SILVA	3081	VENDEDOR BRONZE
071.320.277-78	60123389100	ANITKA1.A01 CLAUBER SANTANNA CORREA	3086	VENDEDOR BRONZE
819.101.427-00	09753603703	ANITM1.A01 JOSEMAR DA SILVA	3087	VENDEDOR BRONZE
108.192.877-84	60123389100	ANITM1.A01 SABRINA BARROS MENDONÇA	3088	VENDEDOR BRONZE
019.048.367-98	09753603703	ANITKA1.A01 ROBSON AUGUSTO ROMERO	3089	VENDEDOR BRONZE
013.793.117-48	12268115747	ANITM1.A01 LUIZ CLAUDIO DE OLIVEIRA RAMO	3093	VENDEDOR BRONZE
"""


# =========================
# CONFIG
# =========================

COLUNAS_ALVO = ["CPF Usuário*", "CPF Superior*", "Nome do Usuário*", "Código Externo", "Perfil*"]
CPF_SUPERIOR_FIXO_GER_COOR = "15980285709"

# Quando não encontrar ninguém no banco:
NAO_ENCONTRADO = "NÃO ENCONTRADO"


# =========================
# LOGS (UI + arquivo)
# =========================

LOG_BUFFER = io.StringIO()

def setup_logger() -> logging.Logger:
    logger = logging.getLogger("fini_plus_app")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    ui_handler = logging.StreamHandler(LOG_BUFFER)
    ui_handler.setFormatter(fmt)
    logger.addHandler(ui_handler)

    Path("logs").mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler("logs/app.log", encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    return logger

logger = setup_logger()

def show_logs_ui(expanded: bool = True) -> None:
    txt = LOG_BUFFER.getvalue().strip()
    if txt:
        with st.expander("📋 Logs (debug)", expanded=expanded):
            st.code(txt, language="text")


# =========================
# UTILITÁRIOS
# =========================

def safe_str(x) -> str:
    if x is None:
        return ""
    if isinstance(x, float) and pd.isna(x):
        return ""
    return str(x).strip()

def is_blank(x) -> bool:
    s = safe_str(x)
    return s == "" or s.lower() in {"nan", "none"}

def normalize_digits(x) -> str:
    return "".join(ch for ch in safe_str(x) if ch.isdigit())

def ensure_dirs():
    Path("output").mkdir(parents=True, exist_ok=True)
    Path("logs").mkdir(parents=True, exist_ok=True)

def norm_col_name(s: str) -> str:
    s = safe_str(s).lower()
    s = s.replace("*", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s

def find_best_column(df: pd.DataFrame, desired: List[str]) -> Optional[str]:
    """
    desired = lista de nomes esperados (já normalizados)
    """
    mapping = {c: norm_col_name(c) for c in df.columns}
    for want in desired:
        for original, normalized in mapping.items():
            if normalized == want:
                return original
    return None

def ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
    for c in COLUNAS_ALVO:
        if c not in df.columns:
            df[c] = ""
    return df


# =========================
# PARSE DO BANCO INTERNO
# =========================

@dataclass
class InternalRecord:
    regiao: str
    cpf_usuario_norm: str
    cpf_usuario_raw: str
    cpf_superior_norm: str
    cpf_superior_raw: str
    nome: str
    codigo_externo_raw: str
    codigo_externo_norm: str
    perfil: str

def parse_internal_bank(text: str) -> pd.DataFrame:
    """
    Retorna DF com CPFs e códigos em 2 formatos:
    - *_raw (como veio no texto)
    - *_norm (só dígitos), pra fazer match
    """
    logger.info("Parseando banco interno...")
    regiao_atual = None
    rows: List[InternalRecord] = []

    lines = [ln.rstrip("\n") for ln in text.splitlines()]
    for ln in lines:
        line = ln.strip()
        if not line:
            continue

        m = re.match(r"^REGI[ÃA]O\s+(.+):\s*$", line, flags=re.IGNORECASE)
        if m:
            regiao_atual = safe_str(m.group(1)).upper()
            continue

        if line.lower().startswith("cpf usuário") or line.lower().startswith("cpf usuario"):
            continue

        if not regiao_atual:
            continue

        # split por TAB se existir; senão por 2+ espaços
        if "\t" in line:
            parts = [p.strip() for p in line.split("\t")]
        else:
            parts = re.split(r"\s{2,}", line)

        if len(parts) < 3:
            continue

        cpf_usuario_raw = safe_str(parts[0])
        cpf_superior_raw = safe_str(parts[1]) if len(parts) >= 2 else ""
        nome = safe_str(parts[2]) if len(parts) >= 3 else ""
        codigo_externo_raw = safe_str(parts[3]) if len(parts) >= 4 else ""
        perfil = safe_str(parts[4]) if len(parts) >= 5 else ""

        # Ajuste quando perfil cai em "Código Externo"
        if codigo_externo_raw and not perfil:
            if not re.fullmatch(r"\d+", normalize_digits(codigo_externo_raw)):
                perfil = codigo_externo_raw
                codigo_externo_raw = ""

        cpf_usuario_norm = normalize_digits(cpf_usuario_raw)
        if not cpf_usuario_norm:
            continue

        cpf_superior_norm = normalize_digits(cpf_superior_raw)
        codigo_externo_norm = normalize_digits(codigo_externo_raw)

        rows.append(
            InternalRecord(
                regiao=regiao_atual,
                cpf_usuario_norm=cpf_usuario_norm,
                cpf_usuario_raw=cpf_usuario_raw,
                cpf_superior_norm=cpf_superior_norm,
                cpf_superior_raw=cpf_superior_raw,
                nome=nome,
                codigo_externo_raw=codigo_externo_raw,
                codigo_externo_norm=codigo_externo_norm,
                perfil=perfil,
            )
        )

    df = pd.DataFrame([r.__dict__ for r in rows])
    if df.empty:
        raise RuntimeError("Banco interno ficou vazio após parse. Verifique o texto colado.")
    logger.info("Banco interno carregado: %d registros", len(df))
    return df


# =========================
# REGRAS DE PERFIL (para CPF Superior)
# =========================

def is_gerente(perfil: str) -> bool:
    p = safe_str(perfil).upper()
    return "GERENTE" in p or ".GER" in p or p.strip() == "GER"

def is_coordenador(perfil: str) -> bool:
    p = safe_str(perfil).upper()
    return "COORD" in p

def is_promotor(perfil: str) -> bool:
    p = safe_str(perfil).upper()
    return "PROMOTOR" in p

def get_rj_coords(df_bank: pd.DataFrame) -> List[Tuple[str, str]]:
    """
    Retorna lista de (cpf_norm, cpf_raw) dos coords do RJ
    """
    df_rj = df_bank[df_bank["regiao"].str.upper().eq("RJ")]
    coords = df_rj[df_rj["perfil"].str.contains("coord", case=False, na=False)]
    coords_merch = coords[coords["perfil"].str.contains("merch", case=False, na=False)]
    use = coords_merch if not coords_merch.empty else coords
    out = []
    for _, r in use.iterrows():
        cn = safe_str(r["cpf_usuario_norm"])
        cr = safe_str(r["cpf_usuario_raw"])
        if cn:
            out.append((cn, cr))
    # remove duplicados por norm mantendo o primeiro raw
    seen = set()
    uniq = []
    for cn, cr in out:
        if cn not in seen:
            seen.add(cn)
            uniq.append((cn, cr))
    return uniq

def compute_cpf_superior(
    rec_bank: pd.Series,
    promotor_rj_index: int,
    rj_coords: List[Tuple[str, str]],
) -> Tuple[str, str]:
    """
    Retorna (cpf_superior_norm, cpf_superior_raw) aplicando regras:
    - gerente/coordenador: superior = 15980285709
    - promotor RJ: alterna entre coords RJ (raw vindo do banco)
    - senão: usa o cpf_superior do banco
    """
    perfil = safe_str(rec_bank["perfil"])
    regiao = safe_str(rec_bank["regiao"]).upper()

    if is_gerente(perfil) or is_coordenador(perfil):
        return (normalize_digits(CPF_SUPERIOR_FIXO_GER_COOR), CPF_SUPERIOR_FIXO_GER_COOR)

    if is_promotor(perfil) and regiao == "RJ" and rj_coords:
        idx = promotor_rj_index % len(rj_coords)
        cn, cr = rj_coords[idx]
        return (cn, cr)

    return (safe_str(rec_bank["cpf_superior_norm"]), safe_str(rec_bank["cpf_superior_raw"]))


# =========================
# PROCESSAMENTO (preencher vazios)
# =========================

def match_record(
    bank_by_cpf: Dict[str, pd.Series],
    bank_by_code: Dict[str, pd.Series],
    cpf_raw: str,
    codigo_raw: str,
) -> Optional[pd.Series]:
    cpf_norm = normalize_digits(cpf_raw)
    if cpf_norm and cpf_norm in bank_by_cpf:
        return bank_by_cpf[cpf_norm]

    code_norm = normalize_digits(codigo_raw)
    if code_norm and code_norm in bank_by_code:
        return bank_by_code[code_norm]

    return None

def fill_missing_fields(
    df_in: pd.DataFrame,
    df_bank: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Preenche somente campos vazios em df_in usando df_bank.
    Retorna (df_out, df_nao_encontrados).
    """
    df = df_in.copy()
    df = ensure_columns(df)

    # Índices do banco
    bank_by_cpf = {safe_str(r["cpf_usuario_norm"]): r for _, r in df_bank.iterrows() if safe_str(r["cpf_usuario_norm"])}
    bank_by_code = {safe_str(r["codigo_externo_norm"]): r for _, r in df_bank.iterrows() if safe_str(r["codigo_externo_norm"])}

    rj_coords = get_rj_coords(df_bank)
    if rj_coords:
        logger.info("Coords RJ detectados: %s", ", ".join([cr for _, cr in rj_coords]))
    else:
        logger.warning("Nenhum coordenador RJ detectado no banco.")

    nao_encontrados = []
    promotor_rj_count = 0

    for i, row in df.iterrows():
        cpf_in_raw = safe_str(row.get("CPF Usuário*", ""))
        code_in_raw = safe_str(row.get("Código Externo", ""))

        rec = match_record(bank_by_cpf, bank_by_code, cpf_in_raw, code_in_raw)

        if rec is None:
            # marca como não encontrado (mas sem destruir o que já existe)
            nao_encontrados.append({
                "linha": i + 2,  # Excel geralmente começa na linha 2
                "CPF Usuário*": cpf_in_raw,
                "Código Externo": code_in_raw,
            })
            if is_blank(row.get("Nome do Usuário*", "")):
                df.at[i, "Nome do Usuário*"] = NAO_ENCONTRADO
            if is_blank(row.get("Perfil*", "")):
                df.at[i, "Perfil*"] = NAO_ENCONTRADO
            continue

        # Perfil do banco
        perfil_bank = safe_str(rec["perfil"])
        regiao_bank = safe_str(rec["regiao"]).upper()

        promotor_index = promotor_rj_count
        if is_promotor(perfil_bank) and regiao_bank == "RJ":
            promotor_rj_count += 1

        cpf_sup_norm, cpf_sup_raw = compute_cpf_superior(rec, promotor_index, rj_coords)

        # Preenche somente se estiver vazio no arquivo enviado
        if is_blank(row.get("CPF Usuário*", "")):
            # manter formato do banco
            df.at[i, "CPF Usuário*"] = safe_str(rec["cpf_usuario_raw"])

        if is_blank(row.get("CPF Superior*", "")):
            df.at[i, "CPF Superior*"] = cpf_sup_raw

        if is_blank(row.get("Nome do Usuário*", "")):
            df.at[i, "Nome do Usuário*"] = safe_str(rec["nome"])

        if is_blank(row.get("Código Externo", "")):
            df.at[i, "Código Externo"] = safe_str(rec["codigo_externo_raw"])

        if is_blank(row.get("Perfil*", "")):
            df.at[i, "Perfil*"] = perfil_bank

    # Garantir ordem das colunas alvo (mantendo outras colunas do arquivo se existirem)
    # Aqui: deixa as colunas do usuário intactas, mas coloca as alvo primeiro:
    other_cols = [c for c in df.columns if c not in COLUNAS_ALVO]
    df = df[COLUNAS_ALVO + other_cols]

    df_nao = pd.DataFrame(nao_encontrados)
    return df, df_nao


def to_excel_bytes(df: pd.DataFrame) -> bytes:
    """
    Gera bytes de um .xlsx para download.
    """
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="resultado")
    return output.getvalue()


# =========================
# STREAMLIT UI
# =========================

st.set_page_config(page_title="Fini Plus - Preencher base", page_icon="🍬", layout="wide")
st.title("🍬 Fini Plus")
st.caption("O app preenche campos vazios comparando com o banco interno por CPF ou Código Externo. Logs em tela e em logs/app.log.")

ensure_dirs()

# Carrega banco
try:
    df_bank = parse_internal_bank(BANCO_INTERNO_TEXTO)
except Exception:
    logger.exception("Erro ao carregar banco interno.")
    st.error("Erro ao carregar banco interno. Veja logs abaixo.")
    show_logs_ui(expanded=True)
    st.stop()

with st.expander("📚 Banco interno (prévia)", expanded=False):
    st.dataframe(df_bank.head(50), use_container_width=True, hide_index=True)
    st.caption(f"Total no banco: {len(df_bank)}")

uploaded = st.file_uploader("📤 Envie seu arquivo Excel (.xlsx)", type=["xlsx"])

if uploaded is not None:
    st.info(f"Arquivo recebido: {uploaded.name}")

    if st.button("⚙️ Preencher e Gerar Excel", use_container_width=True):
        try:
            logger.info("Lendo Excel de entrada: %s", uploaded.name)
            file_bytes = uploaded.read()
            df_in = pd.read_excel(io.BytesIO(file_bytes))
            df_in.columns = [safe_str(c) for c in df_in.columns]
            logger.info("Entrada: %d linhas / %d colunas", df_in.shape[0], df_in.shape[1])

            df_out, df_nao = fill_missing_fields(df_in, df_bank)

            # salvar no disco (output/)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = Path("output") / f"resultado_preenchido_{stamp}.xlsx"

            with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
                df_out.to_excel(writer, index=False, sheet_name="resultado")
                if not df_nao.empty:
                    df_nao.to_excel(writer, index=False, sheet_name="nao_encontrados")

            logger.info("Arquivo gerado: %s", out_path.as_posix())

            st.success("✅ Arquivo preenchido gerado com sucesso!")
            st.write("Prévia (primeiras linhas):")
            st.dataframe(df_out.head(200), use_container_width=True, hide_index=True)

            if not df_nao.empty:
                st.warning(f"⚠️ {len(df_nao)} linhas não encontradas no banco. Veja aba 'nao_encontrados' no Excel.")
                st.dataframe(df_nao, use_container_width=True, hide_index=True)

            # download em bytes
            excel_bytes = to_excel_bytes(df_out)
            st.download_button(
                "⬇️ Baixar Excel preenchido (.xlsx)",
                data=excel_bytes,
                file_name=f"resultado_preenchido_{stamp}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

        except Exception:
            logger.exception("Erro ao processar e preencher Excel.")
            st.error("Erro ao processar o arquivo. Veja logs abaixo.")
            show_logs_ui(expanded=True)
            st.stop()

show_logs_ui(expanded=False)
st.caption("📁 Saídas em output/ | Logs em logs/app.log")
