import streamlit as st
import pandas as pd
import plotly.express as px
import dados.enem as db

def renderizar():
    id_municipio_principal = db.obter_municipio_selecionado()
    ids_municipios_multiplos = db.obter_municipios_selecionados()
    anos_selecionados = db.obter_anos_selecionados()

    todos_ids = list(set([id_municipio_principal] + ids_municipios_multiplos))
    municipios_ordenados = []
    for id_m in todos_ids:
        nome = db.obter_nome_municipio(id_m)
        if nome:
            municipios_ordenados.append((nome, id_m))

    municipios_ordenados.sort(key=lambda x: x[0])

    if not anos_selecionados or not todos_ids:
        st.info("Selecione municípios e anos para ver o gráfico comparativo.")
        return

    data_grafico = []

    for ano in anos_selecionados:
        for nome, id_m in municipios_ordenados:
            df_enem = db.obter_dados(ano, id_m)
            if df_enem is not None and not df_enem.empty:
                qtd_inscritos = len(df_enem)
                data_grafico.append({"ano": ano, "municipio": nome, "inscritos": qtd_inscritos})

    df = pd.DataFrame(data_grafico)

    if df.empty:
        st.info(f"Nenhum inscrito encontrado para os filtros selecionados.")
        return

    df["ano"] = df["ano"].astype(str)

    ordem_alfabetica_nomes = [m[0]for m in municipios_ordenados]

    fig = px.bar(
        df,
        x="ano",
        y="inscritos",
        color="municipio",
        barmode="group",  # barras lado a lado
        labels={"ano": "Ano", "inscritos": "Quantidade de inscritos", "municipio": "Município"},
        title="Quantidade de Inscritos por Município e Ano",
        text="inscritos",
        category_orders={'municipio': ordem_alfabetica_nomes}
    )

    fig.update_traces(textposition="inside", textfont_size=20)
    st.plotly_chart(fig, use_container_width=True)        
