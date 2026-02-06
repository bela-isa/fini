import io
import pandas as pd
import streamlit as st


def df_to_xlsx_bytes(df: pd.DataFrame, sheet_name: str) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    buffer.seek(0)
    return buffer.getvalue()


st.set_page_config(
    page_title="Dividir Relatório por Região",
    page_icon="📄",
    layout="wide",
)

st.title("📄 Dividir Relatório por Região")

st.info(
    "Regras de divisão:\n"
    "- **RIO CAPITAL** → EQUIPE começa com `ALIM RJ`\n"
    "- **RIO SUL** → EQUIPE começa com `ALIM SUL`\n"
    "- **SUL LAGOS (RIO)** → EQUIPE começa com `ALIM NIT`"
)

uploaded_file = st.file_uploader(
    "📤 Envie o arquivo Excel (.xlsx)",
    type=["xlsx"]
)

if uploaded_file is None:
    st.warning("Envie um arquivo Excel para iniciar.")
    st.stop()

try:
    st.info("Lendo arquivo Excel...")
    df = pd.read_excel(uploaded_file)
except Exception as e:
    st.error("Erro ao ler o arquivo Excel.")
    st.exception(e)
    st.stop()

if "EQUIPE" not in df.columns:
    st.error(
        "A coluna **EQUIPE** não foi encontrada no arquivo.\n\n"
        "Verifique se o nome da coluna é exatamente `EQUIPE`."
    )
    st.info(f"Colunas encontradas: {list(df.columns)}")
    st.stop()

# Garantia contra NaN
equipe = df["EQUIPE"].fillna("").astype(str)

df_rio_capital = df[equipe.str.startswith("ALIM RJ")].copy()
df_rio_sul = df[equipe.str.startswith("ALIM SUL")].copy()
df_sul_lagos = df[equipe.str.startswith("ALIM NIT")].copy()

st.success("Relatório dividido com sucesso!")

st.subheader("Resumo")
st.write(f"- **RIO CAPITAL:** {len(df_rio_capital)} linhas")
st.write(f"- **RIO SUL:** {len(df_rio_sul)} linhas")
st.write(f"- **SUL LAGOS (RIO):** {len(df_sul_lagos)} linhas")

with st.expander("Prévia — RIO CAPITAL"):
    st.dataframe(df_rio_capital, use_container_width=True, hide_index=True)

with st.expander("Prévia — RIO SUL"):
    st.dataframe(df_rio_sul, use_container_width=True, hide_index=True)

with st.expander("Prévia — SUL LAGOS (RIO)"):
    st.dataframe(df_sul_lagos, use_container_width=True, hide_index=True)

st.subheader("⬇️ Downloads")

st.download_button(
    "Baixar relatorio_RIO_CAPITAL.xlsx",
    data=df_to_xlsx_bytes(df_rio_capital, "RIO_CAPITAL"),
    file_name="relatorio_RIO_CAPITAL.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
)

st.download_button(
    "Baixar relatorio_RIO_SUL.xlsx",
    data=df_to_xlsx_bytes(df_rio_sul, "RIO_SUL"),
    file_name="relatorio_RIO_SUL.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
)

st.download_button(
    "Baixar relatorio_SUL_LAGOS_RIO.xlsx",
    data=df_to_xlsx_bytes(df_sul_lagos, "SUL_LAGOS_RIO"),
    file_name="relatorio_SUL_LAGOS_RIO.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
)
