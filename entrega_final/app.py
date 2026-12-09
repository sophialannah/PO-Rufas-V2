"""Streamlit demonstration backed by archived experiments."""

import json
from pathlib import Path
import subprocess
import sys

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs/reconstrucao_v2"
HISTORY = DOCS / "etapa03/experimento"
OBS = DOCS / "etapa05b/resultados"
LOCAL = ROOT / "entrega_final"

st.set_page_config(page_title="PO-RuFaS V2 | Pesquisa Operacional", layout="wide")
st.markdown("""<style>
[data-testid="stSidebar"] {background:#e9f0eb;}
[data-testid="stMainBlockContainer"] {max-width:1130px;}
h1,h2,h3 {color:#183e35;}
</style>""", unsafe_allow_html=True)
st.sidebar.title("PO-RuFaS V2")
st.sidebar.caption("Pesquisa Operacional")
page = st.sidebar.radio("Navegação", (
    "Visão geral", "Modelo matemático", "Exemplo didático", "Instâncias reais", "Evolução do algoritmo",
    "Integração observacional", "Comparação e conclusão", "Análise de Sensibilidade",
))
st.info("HiGHS opera em modo observador. Todas as dietas aplicadas pelo simulador são nativas.")
st.title(page)


@st.cache_data
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data
def table(path):
    return pd.read_csv(path)


def choose_case():
    names = [p.stem for p in sorted(HISTORY.glob("*.json")) if "methods" in read(p)]
    pick = st.selectbox("Instância histórica", names, index=names.index("nrc-automatico"))
    return pick, read(HISTORY / f"{pick}.json")


if page == "Visão geral":
    st.subheader("Formulação de dietas em dois contextos")
    st.markdown("Sophia Lannah Beatriz Ferreira de Sousa e Anderson Alberto da Costa Silva")
    left, right = st.columns(2)
    left.markdown("### Simulador oficial\nO RuFaS prepara o problema, formula com SLSQP e aplica sua seleção nativa.")
    right.markdown("### Pesquisa acadêmica\nCapturas congeladas alimentam SLSQP, Trust-Constr e um algoritmo sequencial que usa HiGHS para cada LP.")
    st.markdown("A contribuição inclui restauração, região de confiança, validação das restrições originais e reparação discreta.")
    st.markdown("**Limite atual** — a política estrita exige viabilidade processada, estoque e parecer oficial positivo. O experimento não liberou candidatas HiGHS.")
elif page == "Modelo matemático":
    st.latex(r"\min_{x\in\mathbb{R}^n}\;c^\top x\quad\text{sujeito a}\quad l_i\leq x_i\leq u_i")
    st.markdown("$x_i$ é kg MS/animal/dia, $c_i$ é USD/kg MS e $D$ é a ingestão total.")
    st.latex(r"D=\sum_i x_i,\quad L_D\le D\le U_D")
    st.latex(r"25\le\frac{\sum_i n_i x_i}{D}\le45,\quad \frac{\sum_i f_in_ix_i}{D}\ge15,\quad\frac{\sum_i e_ix_i}{D}\le7")
    st.latex(r"R_{PM}\le PM(x)\le1.5R_{PM,0},\quad 10\sum_i x_i a_i Ca_i\ge R_{Ca},\quad 10\sum_i x_i b_i P_i\ge\max(R_P,R_{P,proc})")
    st.markdown("No NRC, energia líquida de manutenção e crescimento têm pisos próprios. Lactantes também têm pisos de energia total e lactação. NASEM impõe piso de energia líquida total.")
    st.latex(r"g(x_k+d)\simeq g(x_k)+J_k d,\qquad |d_i|\le \Delta_k s_i")
    st.markdown("Energia e proteína podem mudar de ramo. Cada passo HiGHS é reavaliado nos callbacks originais.")
    with st.expander("Equações completas e fontes"):
        st.markdown((DOCS / "07_MODELO_MATEMATICO_ORIGINAL.md").read_text(encoding="utf-8").replace(r"\[", "$$").replace(r"\]", "$$").replace(r"\(", "$").replace(r"\)", "$"))
elif page == "Exemplo didático":
    st.dataframe([{"Ingrediente": "A", "USD/kg MS": .20, "Proteína g/kg MS": 100},
                  {"Ingrediente": "B", "USD/kg MS": .40, "Proteína g/kg MS": 200}], hide_index=True)
    st.latex(r"\min 0.20x_A+0.40x_B\quad x_A+x_B=10,\quad 100x_A+200x_B\ge 1400")
    st.markdown(r"Com quantidades não negativas, $4\le x_B\le 10$ e $C=2+0{,}20x_B$. Logo, A = 6 kg MS, B = 4 kg MS e o custo é **2,80 USD/animal/dia**.")
    st.latex(r"100(6)+200(4)=1400\text{ g},\qquad 6+4=10\text{ kg MS}")
    st.caption("Dados ilustrativos. A formulação completa usa funções nutricionais do RuFaS.")
elif page == "Instâncias reais":
    name, case = choose_case()
    method = st.selectbox("Método", tuple(case["methods"]))
    record = case["methods"][method]
    st.caption(f"{case['standard']} · {case['category']} · {record['result']['status']}")
    a, b, c = st.columns(3)
    a.metric("Custo bruto · USD/animal/dia", f"{record['raw']['independent_cost']:.8f}")
    b.metric("Custo processado · USD/animal/dia", f"{record['rounded']['independent_cost']:.8f}")
    c.metric("Tempo de solver · s", f"{record['timing_summary']['solver']['median']:.4f}")
    st.write({"Convergência": record["result"]["success"], "Viável no bruto": record["raw"]["feasible"],
              "Viável após arredondar": record["rounded"]["feasible"],
              "Parecer oficial no replay": (record["native_nutrition"] or {}).get("approved")})
    st.dataframe(record["rounded"]["ingredients"], hide_index=True)
    st.dataframe(record["rounded"]["residuals"], hide_index=True)
    repairs = read(DOCS / "etapa04/evidencias/arredondamento.json")
    matched = [item["repair"] for item in repairs if item["instance"] == name and item["method"] == method]
    with st.expander("Reparos históricos e parecer"):
        st.json({"reparos": matched, "parecer": record["native_nutrition"]})
    st.download_button("Baixar evidência JSON", (HISTORY / f"{name}.json").read_bytes(), f"{name}.json")
    if st.button("Executar instância isolada"):
        command = [sys.executable, "-X", "utf8", "-m", "po_rufas_v2.etapa03", "resolver",
                   "--instancia", name, "--metodo", method, "--repeticoes", "1"]
        try:
            completed = subprocess.run(command, cwd=ROOT, capture_output=True, encoding="utf-8", timeout=45)
            st.code(completed.stdout or completed.stderr)
        except subprocess.TimeoutExpired:
            st.warning("A execução isolada atingiu o limite de 45 s.")
elif page == "Evolução do algoritmo":
    _, case = choose_case()
    slp = case["methods"]["HiGHS-SLP"]["slp"]
    trace = pd.DataFrame([{"Iteração": r["iteration"], "Custo USD/animal/dia": r["objective_current"],
                           "Raio": r["radius"], "Fase": r["phase"], "Aceita": r["accepted"],
                           "Motivo": r["reason"]} for r in slp["trace"]])
    st.caption(f"Encerramento · {slp['termination']}")
    if trace.empty:
        st.write("Não houve iterações. Consulte o certificado abaixo.")
        st.json(slp["certificate"])
    else:
        st.line_chart(trace, x="Iteração", y="Custo USD/animal/dia")
        st.line_chart(trace, x="Iteração", y="Raio")
        st.dataframe(trace, hide_index=True)
        step = st.select_slider("Resíduos por iteração", options=trace["Iteração"].tolist())
        item = slp["trace"][step - 1]
        st.write({"Resíduos iniciais": dict(zip(slp["constraint_names"], item["residuals_current"])),
                  "Resíduos da candidata": dict(zip(slp["constraint_names"], item.get("residuals_candidate", [])))})
elif page == "Integração observacional":
    days = st.radio("Janela do freestall NASEM", (1, 7), horizontal=True)
    path = OBS / f"{days}d"
    result, eq, stock = (read(path / file) for file in ("resumo.json", "equivalencia.json", "estoque.json"))
    a, b, c = st.columns(3)
    a.metric("Formulações distintas", result["distinct"])
    b.metric("Compras nativas · USD", f"{sum(r['purchase_usd'] for r in stock['ledger'].values()):.2f}")
    c.metric("CSV idêntico", "Sim" if eq["byte_equal"] else "Não")
    st.caption("Datas de formulação · " + ", ".join(result["formulation_dates"]))
    st.dataframe(table(path / "comparacao.csv"), hide_index=True)
    st.subheader("Movimentação por ingrediente · kg MS")
    st.dataframe(pd.DataFrame.from_dict(stock["ledger"], orient="index"))
    with st.expander("Hashes e equivalência"):
        st.json(eq)
elif page == "Comparação e conclusão":
    path = OBS / "7d"
    results = table(path / "comparacao.csv")
    comparable = results.dropna(subset=["stock_delta_usd_animal_day"])
    if not comparable.empty:
        pair = comparable.iloc[0]
        st.bar_chart(pd.Series({"SLSQP": pair.slsqp_processed_usd_animal_day,
                               "HiGHS reparado": pair.highs_repaired_usd_animal_day}, name="USD/animal/dia"))
    st.caption("Par comparável com estoque; custo hipotético para HiGHS.")
    st.bar_chart(pd.Series(read(path / "resumo.json")["median_seconds"], name="Mediana · s"))
    st.dataframe([{"Método": m, "Brutas viáveis": r, "Arredondadas viáveis": a, "Convergências": c}
                  for m, r, a, c in (("SLSQP",14,12,14),("Trust-Constr",14,14,14),("HiGHS-SLP",14,11,9))])
    st.caption("Corpus separado de 45 instâncias da Etapa 03.")
    st.warning("Entrega apta como pesquisa comparativa. A aplicação de dietas alternativas permanece bloqueada.")
else:
    sensitivity = LOCAL / "evidencias/sensibilidade"
    if not (sensitivity / "comparacao.csv").exists():
        st.warning("A exportação consolidada ainda está em execução.")
    else:
        data = table(sensitivity / "comparacao.csv")
        instance = st.selectbox("Instância", data.instance.unique())
        filtered = data[data.instance == instance]
        kind = st.selectbox("Tipo de parâmetro", filtered.kind.unique())
        filtered = filtered[filtered.kind == kind]
        name = st.selectbox("Parâmetro", filtered.parameter.unique())
        selected = filtered[filtered.parameter == name]
        st.caption("O diagnóstico usa o avaliador oficial nas médias do curral e no contexto nutricional de referência. A viabilidade usa as restrições perturbadas. O replay individual e a aprovação operacional são avaliações distintas.")
        st.dataframe(selected, hide_index=True, column_config={
            "official": "Diagnóstico nutricional de referência (médias do curral)",
        })
        viable = selected[selected.raw_feasible]
        if not viable.empty:
            st.line_chart(viable.pivot(index="percent", columns="method", values="raw_cost_usd_animal_day"))
        scenario = st.selectbox("Cenário de composição", selected.scenario.unique())
        details = read(sensitivity / scenario)
        for method, row in details["methods"].items():
            with st.expander(method):
                st.dataframe(row.get("raw", {}).get("ingredients", []))
                st.dataframe(row.get("raw", {}).get("residuals", []))
        with st.expander("Disponibilidade operacional NASEM"):
            st.dataframe(table(sensitivity / "estoque.csv"), hide_index=True)
        with st.expander("Diagrama tornado do custo bruto"):
            method = st.selectbox("Método para o tornado", filtered.method.unique())
            graphic = sensitivity / f"tornado-{instance}-{method}.png"
            if graphic.exists():
                st.image(graphic)
