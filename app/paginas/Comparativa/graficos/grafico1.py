import streamlit as st
import pandas as pd
import plotly.express as px
import dados.enem as db

def renderizar():
    id_municipio_principal = db.obter_municipio_selecionado()
    nome_municipio = db.obter_nome_municipio(id_municipio_principal)
    anos_selecionados = db.obter_anos_selecionados()

    if not anos_selecionados:
        st.info(f"Selecione um ou mais anos para ver o gráfico de inscritos em {nome_municipio}")
        return

    data = []

    for ano in anos_selecionados:
        qtde_base = 5000 + (int(ano) - 2018) * 1000
        data.append({"Ano": ano, "Inscritos": qtde_base})

    df = pd.DataFrame(data)

    # Criar gráfico de barras
    fig = px.bar(
        df,
        x="Ano",
        y="Inscritos",
        text="Inscritos",  # mostra os valores nas barras
        title=f"Quantidades de inscritos por ano em {nome_municipio}"
    )

    # Ajustar posição do texto
    fig.update_traces(textposition="inside", textfont_size=20)

    # Ajustar títulos dos eixos
    fig.update_layout(
        yaxis_title="Qtd. inscritos",
        xaxis_title="Ano"
    )

    # Mostrar no Streamlit
    st.plotly_chart(fig, use_container_width=True)        
