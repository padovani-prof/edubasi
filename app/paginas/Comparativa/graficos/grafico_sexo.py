import streamlit as st
import pandas as pd
import plotly.express as px
import dados.enem as db

def renderizar(df_recebido: pd.DataFrame = None):
    id_municipio_principal = db.obter_municipio_selecionado()
    ids_municipios_multiplos = db.obter_municipios_selecionados()
    anos_selecionados = db.obter_anos_selecionados()

    todos_ids = set([id_municipio_principal] + ids_municipios_multiplos)

    municipios_ordenados = []
    for id_m in todos_ids:
        nome = db.obter_nome_municipio(id_m)
        if nome:
            municipios_ordenados.append((nome, id_m))
    municipios_ordenados.sort(key=lambda x: x[0])

    municipios_analise = [nome for nome, id_m in municipios_ordenados]
    todos_ids_ordenados = [id_m for nome, id_m in municipios_ordenados]

    with st.expander("Informações sobre gênero"):
        if not todos_ids or not anos_selecionados:
            st.info("Selecione um ou mais anos para analisar a distribuição por sexo.")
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
                st.info("Nenhum dado encontrado.")
                return

            df_total = pd.concat(lista_dfs_total, ignore_index=True)

        if df_total.empty:
            st.warning("Nenhum dado encontrado para os filtros selecionados.")
            return

        #st.write(f"DEBUG: O DataFrame tem {len(df_total)} linhas.")

#================================== Filtragem ==================================

        df_pizza_agregado = df_total.groupby("TP_SEXO").size().reset_index(name="Quantidade")

        df_pizza_agregado["Gênero"] = df_pizza_agregado["TP_SEXO"].replace({'M': 'Masculino', 'F': 'Feminino'})
        df_pizza_agregado["Percentual"] = (
                    df_pizza_agregado["Quantidade"] / df_pizza_agregado["Quantidade"].sum() * 100).round(1)

        df_pizza = df_pizza_agregado[['Gênero', 'Quantidade', 'Percentual']]

        # 2. --- BUSCA E AGREGAÇÃO DE DADOS POR ANO (PARA BARRAS) ---
        data_bar = []
        for ano in anos_selecionados:
            df_ano = df_total[df_total['NU_ANO'] == int(ano)]

            df_agregado_ano = df_ano.groupby('TP_SEXO').size().reset_index(name='Quantidade')
            df_agregado_ano["Ano"] = str(ano)

            data_bar.append(df_agregado_ano)

        df_bar_total = pd.concat(data_bar, ignore_index=True)

        df_bar_total["Percentual"] = df_bar_total.groupby("Ano")["Quantidade"].transform(
            lambda x: x / x.sum() * 100).round(1)
        df_bar_total["Gênero"] = df_bar_total["TP_SEXO"].replace({'M': 'Masculino', 'F': 'Feminino'})

        df_bar = df_bar_total.copy()
        # ------------------------------------------------------------

        cores = {"M": "#83C9FF", "F": "#0068C9"}

        # ----------------------------
        # Coluna 1: gráfico de pizza
        # ----------------------------
        cols = st.columns(3)
        ids_e_nomes = list(zip(todos_ids_ordenados, municipios_analise))
        for ix, (id_mun, nome_mun) in enumerate(ids_e_nomes):
            if ix > 0 and ix % 3 == 0:
                cols = st.columns(3)

            with cols[ix % 3]:
                df_mun_filtrado = df_total[df_total['ID_MUNICIPIO'] == id_mun]

                df_pizza_mun = df_mun_filtrado.groupby("TP_SEXO").size().reset_index(name="Quantidade")
                df_pizza_mun["Gênero"] = df_pizza_mun["TP_SEXO"].replace({'M': 'Masculino', 'F': 'Feminino'})

                if df_pizza_mun.empty:
                    st.info(f"Sem dados sobre gênero em {nome_mun} para os anos selecionados.")
                    continue

                fig_pie = px.pie(
                    df_pizza_mun,
                    names="Gênero",
                    values="Quantidade",
                    title=f"Percentuais de inscritos por gênero em {nome_mun}",
                    color="Gênero",
                    color_discrete_map=cores
                )
                fig_pie.update_traces(textinfo="percent+label", hoverinfo='label', textfont_size=20)
                st.plotly_chart(fig_pie, use_container_width=True, key=f"pie_{id_mun}")

        # ----------------------------
        # Coluna 2: gráfico de barras empilhadas
        # ----------------------------
        tabs = st.tabs(municipios_analise)
        for ix, tab in enumerate(tabs):
            id_mun_aba = todos_ids_ordenados[ix]
            nome_mun_aba = municipios_analise[ix]

            with tab:
                df_mun_filtrado = df_total[df_total['ID_MUNICIPIO'] == id_mun_aba].copy()

                if df_mun_filtrado.empty:
                    st.info(f"Sem dados por ano em {nome_mun_aba} para os filtros selecionados.")
                    continue

                df_mun_agregado = df_mun_filtrado.groupby(['NU_ANO', 'TP_SEXO']).size().reset_index(name='Quantidade')

                df_mun_agregado["Percentual"] = df_mun_agregado.groupby("NU_ANO")["Quantidade"].transform(lambda x: x / x.sum() * 100).round(1)
                df_mun_agregado["Gênero"] = df_mun_agregado["TP_SEXO"].replace({'M': 'Masculino', 'F': 'Feminino'})
                df_mun_agregado["Ano"] = df_mun_agregado["NU_ANO"].astype(str)

                fig_bar = px.bar(
                    df_mun_agregado,
                    x="Ano",
                    y="Percentual",
                    color="Gênero",
                    text="Percentual",  # mostrar percentuais nas barras
                    hover_data=["Quantidade"],  # quantidade no hover
                    title=f"Percentual de inscritos por gênero por ano em {nome_mun_aba}",
                    color_discrete_map=cores
                )
                fig_bar.update_traces(texttemplate="%{text}%", textposition="inside", textfont_size=20)
                fig_bar.update_layout(barmode="stack", yaxis_title="Percentual (%)")
                st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_{id_mun_aba}")