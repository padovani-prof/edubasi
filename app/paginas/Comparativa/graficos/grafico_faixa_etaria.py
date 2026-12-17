import streamlit as st
import pandas as pd
import plotly.express as px
import dados.enem as db


def renderizar(df_recebido: pd.DataFrame = None):
    id_municipio_principal = db.obter_municipio_selecionado()
    ids_municipios_multiplos = db.obter_municipios_selecionados()
    anos_selecionados = db.obter_anos_selecionados()

    todos_ids = set([id_municipio_principal] + ids_municipios_multiplos)

    # Organização dos municípios por nome
    municipios_ordenados = []
    for id_m in todos_ids:
        nome = db.obter_nome_municipio(id_m)
        if nome:
            municipios_ordenados.append((nome, id_m))
    municipios_ordenados.sort(key=lambda x: x[0])

    municipios_analise = [nome for nome, id_m in municipios_ordenados]
    todos_ids_ordenados = [id_m for nome, id_m in municipios_ordenados]

    with st.expander("Informações sobre Faixa Etária"):
        if not todos_ids or not anos_selecionados:
            st.info("Selecione municípios e anos para analisar a faixa etária.")
            return

        if df_recebido is not None:
            df_total = df_recebido
        else:
            lista_dfs_total = []
            for id_m in todos_ids:
                for ano in anos_selecionados:
                    df_enem = db.obter_dados(ano, id_m)
                    if df_enem is not None and not df_enem.empty:
                        df_enem['NU_ANO'] = int(ano)
                        df_enem['ID_MUNICIPIO'] = id_m
                        lista_dfs_total.append(df_enem)

            if not lista_dfs_total:
                st.info("Nenhum dado encontrado para os filtros selecionados.")
                return

            df_total = pd.concat(lista_dfs_total, ignore_index=True)

        if df_total.empty:
            st.warning("Nenhum dado encontrado para os filtros selecionados.")
            return

        # Mapeamento detalhado para o gráfico vertical
        mapeamento_detalhado = {
            1: "Menor de 17 anos",
            2: "17 anos",
            3: "18 anos",
            4: "19 anos",
            5: "20 anos",
            6: "21 anos",
            7: "22 anos",
            8: "23 anos",
            9: "24 anos",
            10: "25 anos",
            11: "26-30 anos",
            12: "31-35 anos",
            13: "36-40 anos",
            14: "41-45 anos",
            15: "46-50 anos",
            16: "51-55 anos",
            17: "56-60 anos",
            18: "61-65 anos",
            19: "66-70 anos",
            20: "Maior de 70 anos"
        }

        def mapear_decada(codigo):
            try:
                c = int(codigo)
                if c <= 5: return "Até 20 anos"
                if c <= 10: return "Até 30 anos"
                if c <= 13: return "Até 40 anos"
                if c <= 15: return "Até 50 anos"
                if c <= 17: return "Até 60 anos"
                return "Até 70 anos"
            except:
                return "Não Informado"

        df_total["TP_FAIXA_ETARIA_NUM"] = pd.to_numeric(df_total["TP_FAIXA_ETARIA"], errors='coerce')
        df_total["Decada"] = df_total["TP_FAIXA_ETARIA_NUM"].apply(mapear_decada)
        df_total["Faixa_Desc"] = df_total["TP_FAIXA_ETARIA_NUM"].map(mapeamento_detalhado)

        # --- A) GRÁFICO DE PIZZA (PROPORÇÃO POR DÉCADA - TODOS OS ANOS) ---
        cols = st.columns(3)
        for ix, (id_mun, nome_mun) in enumerate(zip(todos_ids_ordenados, municipios_analise)):
            if ix > 0 and ix % 3 == 0:
                cols = st.columns(3)

            with cols[ix % 3]:
                df_mun_pizza = df_total[df_total['ID_MUNICIPIO'] == id_mun]
                df_pizza_data = df_mun_pizza.groupby("Decada").size().reset_index(name="Quantidade")

                fig_pie = px.pie(
                    df_pizza_data,
                    names="Decada",
                    values="Quantidade",
                    title=nome_mun,
                    hole=0.4
                )
                fig_pie.update_traces(textinfo="percent", textfont_size=14)
                st.plotly_chart(fig_pie, use_container_width=True)

        st.divider()

        # --- B) ABAS POR MUNICÍPIO (GRÁFICOS DE BARRA) ---
        tabs = st.tabs(municipios_analise)
        for ix, tab in enumerate(tabs):
            id_mun = todos_ids_ordenados[ix]
            nome_mun = municipios_analise[ix]

            with tab:
                df_mun = df_total[df_total['ID_MUNICIPIO'] == id_mun].copy()

                # 1. Gráfico de Barras Vertical (Proporção por Idade Detalhada)
                df_vert = df_mun.groupby("Faixa_Desc").size().reset_index(name="Quantidade")
                if not df_vert.empty:
                    df_vert["Percentual"] = (df_vert["Quantidade"] / df_vert["Quantidade"].sum() * 100).round(1)

                # Ordenar para que faça sentido visual (Menor para maior idade)
                    ordem_idades = [v for v in mapeamento_detalhado.values() if v in df_vert["Faixa_Desc"].unique()]
                    #df_vert["Faixa_Desc"] = pd.Categorical(df_vert["Faixa_Desc"], categories=ordem_idades, ordered=True)
                    #df_vert = df_vert.sort_values("Faixa_Desc")

                    fig_vert = px.bar(
                        df_vert,
                        x="Percentual",  # Invertido para ser barra horizontal como na imagem detalhada
                        y="Faixa_Desc",
                        text="Percentual",
                        category_orders={"Faixa_Desc": ordem_idades},
                        title=f"Proporção por idade em {nome_mun}",
                        labels={"Faixa_Desc": "Idade", "Percentual": "Percentual (%)"}
                    )
                    fig_vert.update_traces(texttemplate="%{text}%", textposition="outside")
                    #fig_vert.update_layout(yaxis={'categoryorder': 'trace'}, height=600)
                    st.plotly_chart(fig_vert, use_container_width=True, key=f"v_bar_{id_mun}")
                else:
                    st.warning("Dados de idade não disponíveis para este município.")

                # 2. Gráfico de Barras Horizontal (Percentual por década e Ano)
                df_horiz = df_mun.groupby(["NU_ANO", "Decada"]).size().reset_index(name="Quantidade")
                df_horiz["Percentual"] = df_horiz.groupby("NU_ANO")["Quantidade"].transform(
                    lambda x: x / x.sum() * 100).round(1)
                df_horiz["Ano"] = df_horiz["NU_ANO"].astype(str)

                fig_horiz = px.bar(
                    df_horiz,
                    x="Decada",
                    y="Percentual",
                    color="Ano",
                    barmode="group",
                    text="Percentual",
                    title=f"Percentual de pessoas por década e Ano em {nome_mun}"
                )
                fig_horiz.update_traces(texttemplate="%{text}%", textposition="outside")
                st.plotly_chart(fig_horiz, use_container_width=True)