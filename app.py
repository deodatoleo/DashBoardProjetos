from __future__ import annotations

import os
from datetime import date
import streamlit as st
import pandas as pd

from config import DEFAULT_GOAL_COMPLETED, DEFAULT_GOAL_DEADLINE, PII_COLUMNS
from dataset import load_data
from functions.kpis import compute_kpis, compute_goal_completed_by_deadline
from functions.charts import status_pie, interviews_by_country, sample_criteria, schedule_timeline
from functions.pdf_report import generate_pdf_report

st.set_page_config(page_title="Smart Research | Interview Dashboard", layout="wide")

# =========================
# SECURITY / ACCESS (PII gate)
# =========================
# Configure in .streamlit/secrets.toml:
# [security]
# show_pii_password = "strong-password"
def pii_gate() -> bool:
    sec = st.secrets.get("security", {})
    pwd = sec.get("show_pii_password", "")
    if not pwd:
        return False

    with st.sidebar.expander("🔒 Acesso a PII", expanded=False):
        entered = st.text_input("Senha para exibir PII", type="password")
        if entered and entered == pwd:
            st.success("PII liberado nesta sessão.")
            return True
        if entered and entered != pwd:
            st.error("Senha inválida.")
    return False


# =========================
# DATA SOURCE
# =========================
st.sidebar.header("Fonte de dados")
source = st.sidebar.radio("Selecionar fonte", ["Excel (local)", "Google Sheets"], index=0)

if source == "Excel (local)":
    excel_path = st.sidebar.text_input("Caminho do Excel", value="Uber Rider 23 - Interview - Report.xlsx")
    df = load_data(source="excel", excel_path=excel_path)
else:
    df = load_data(
        source="gsheet",
        sheet_id=st.secrets["sheet_id"],
        worksheet_name=st.secrets.get("worksheet_name", "Interview Report"),
        service_account_info=st.secrets["gcp_service_account"],
    )

show_pii = pii_gate()

# =========================
# FILTERS
# =========================
st.sidebar.header("Filtros")

def multiselect(label: str, col: str):
    options = sorted([x for x in df[col].dropna().unique().tolist()])
    return st.sidebar.multiselect(label, options, default=options)

f_country = multiselect("Country", "Country")
f_status = multiselect("Status", "Status")
f_sample = multiselect("Sample Criteria", "Sample Criteria")
f_recruit = multiselect("Recruitment Status", "Recruitment Status")

min_date = df["Schedule "].min()
max_date = df["Schedule "].max()
date_range = st.sidebar.date_input(
    "Período (Schedule)",
    value=(min_date.date() if pd.notna(min_date) else date(2026, 2, 1),
           max_date.date() if pd.notna(max_date) else date(2026, 2, 28)),
)

start_date, end_date = date_range if isinstance(date_range, tuple) else (date_range, date_range)

filtered = df[
    (df["Country"].isin(f_country)) &
    (df["Status"].isin(f_status)) &
    (df["Sample Criteria"].isin(f_sample)) &
    (df["Recruitment Status"].isin(f_recruit)) &
    (df["Schedule "].dt.date >= start_date) &
    (df["Schedule "].dt.date <= end_date)
].copy()

# =========================
# HEADER
# =========================
st.title("📊 Smart Research | Interview Tracking Dashboard")
st.caption("Acompanhamento detalhado de entrevistas (filtros, metas e PDF).")

# =========================
# KPIs
# =========================
kpis = compute_kpis(filtered)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total", kpis["total"])
c2.metric("Completed", kpis["completed"])
c3.metric("Not Started", kpis["not_started"])
c4.metric("Cancelled", kpis["cancelled"])

# =========================
# GOAL
# =========================
st.subheader("🎯 Meta: Completed até o dia definido")
goal = st.number_input("Meta de Completed", min_value=0, value=DEFAULT_GOAL_COMPLETED, step=1)
deadline = st.date_input("Deadline", value=DEFAULT_GOAL_DEADLINE)

goal_result = compute_goal_completed_by_deadline(filtered, goal=int(goal), deadline=deadline)

g1, g2, g3 = st.columns(3)
g1.metric("Meta", goal_result.goal)
g2.metric("Completed até deadline", goal_result.done)
g3.metric("Faltam", goal_result.remaining)

st.progress(goal_result.progress)

if goal_result.hit:
    st.success("✅ Meta batida.")
else:
    st.error("❌ Meta não batida.")


# =========================
# CHARTS
# =========================
st.subheader("📈 Gráficos")
colA, colB = st.columns(2)
fig1 = status_pie(filtered)
fig2 = interviews_by_country(filtered)
colA.plotly_chart(fig1, use_container_width=True)
colB.plotly_chart(fig2, use_container_width=True)

colC, colD = st.columns(2)
fig3 = sample_criteria(filtered)
fig4 = schedule_timeline(filtered)
colC.plotly_chart(fig3, use_container_width=True)
colD.plotly_chart(fig4, use_container_width=True)

# =========================
# TABLE
# =========================
st.subheader("🧾 Lista detalhada")
table = filtered.copy()

if not show_pii:
    for col in PII_COLUMNS:
        if col in table.columns:
            table.drop(columns=[col], inplace=True)

st.dataframe(table, use_container_width=True, hide_index=True)

# =========================
# PDF
# =========================
st.subheader("📄 Relatório em PDF")
pdf_name = st.text_input("Nome do PDF", value="interview_report.pdf")

if st.button("Gerar PDF completo"):
    out_path = os.path.join(".", pdf_name)
    goal_block = {
        "goal": goal_result.goal,
        "done": goal_result.done,
        "remaining": goal_result.remaining,
        "progress": goal_result.progress,
        "hit": goal_result.hit,
        "deadline": str(deadline),
    }

    pdf_path = generate_pdf_report(
        df=filtered,
        kpis=kpis,
        goal_block=goal_block,
        figures=[fig1, fig2, fig3, fig4],
        show_pii=show_pii,
        out_path=out_path,
    )

    with open(pdf_path, "rb") as f:
        st.download_button("⬇️ Baixar PDF", data=f, file_name=pdf_name, mime="application/pdf")
