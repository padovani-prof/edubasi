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
        if nome: municipios_ordenados.append((nome, id_m))
    municipios_ordenados.sort(key=lambda x: x[0])

    municipios_analise = [nome for nome, id_m in municipios_ordenados]
    todos_ids_ordenados = [id_m for nome, id_m in municipios_ordenados]

    with st.expander("Informações sobre cor/raça"):
        if not todos_ids or not anos_selecionados:
            st.info("Selecione filtros para analisar.")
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

        mapeamento_cor_raca = {
            '0': "Não declarado",
            '1': "Branca",
            '2': "Preta",
            '3': "Parda",
            '4': "Amarela",
            '5': "Indígena"
            }

        cores = {
            "Não declarado": "#95A5A6",
            "Branca": "#F7DC6F",
            "Preta": "#2C3E50",
            "Parda": "#D35400",
            "Amarela": "#F1C40F",
            "Indígena": "#27AE60"
        }

        # --- PIZZAS POR CIDADE ---
        cols = st.columns(3)
        for ix, (id_mun, nome_mun) in enumerate(zip(todos_ids_ordenados, municipios_analise)):
            if ix > 0 and ix % 3 == 0:
                cols = st.columns(3)
            with cols[ix % 3]:
                df_mun = df_total[df_total['ID_MUNICIPIO'] == id_mun]
                df_pizza = df_mun.groupby("TP_COR_RACA").size().reset_index(name="Quantidade")
                df_pizza["CorRaca"] = df_pizza["TP_COR_RACA"].replace(mapeamento_cor_raca)

                fig_pie = px.pie(df_pizza, names="CorRaca", values="Quantidade", title=f"Cor/Raça em {nome_mun}", color="CorRaca", color_discrete_map=cores)
                fig_pie.update_traces(textinfo="percent+label", textfont_size=14)
                st.plotly_chart(fig_pie, use_container_width=True, key=f"pie_raca_{id_mun}")

        # --- BARRAS POR ANO EM TABS ---
        tabs = st.tabs(municipios_analise)
        for ix, tab in enumerate(tabs):
            with tab:
                df_mun_tab = df_total[df_total['ID_MUNICIPIO'] == todos_ids_ordenados[ix]].copy()
                df_agregado = df_mun_tab.groupby(['NU_ANO', 'TP_COR_RACA']).size().reset_index(name='Quantidade')
                df_agregado["Percentual"] = df_agregado.groupby("NU_ANO")["Quantidade"].transform(
                    lambda x: x / x.sum() * 100).round(1)
                df_agregado["CorRaca"] = df_agregado["TP_COR_RACA"].replace(mapeamento_cor_raca)
                df_agregado["Ano"] = df_agregado["NU_ANO"].astype(str)

                fig_bar = px.bar(
                    df_agregado,
                    x="Ano",
                    y="Percentual",
                    color="CorRaca",
                    text="Percentual",
                    title=f"Evolução em {municipios_analise[ix]}",
                    barmode="group",
                    color_discrete_map=cores
                )
                fig_bar.update_traces(texttemplate="%{text}%", textposition="outside")
                st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_raca_{todos_ids_ordenados[ix]}")

# import streamlit as st
# import pandas as pd
# import plotly.express as px
# import dados.enem as db
#
# def renderizar():
#     id_municipio_principal = db.obter_municipio_selecionado()
#     ids_municipios_multiplos = db.obter_municipios_selecionados()
#     anos_selecionados = db.obter_anos_selecionados()
#
#     todos_ids = list(set([id_municipio_principal] + ids_municipios_multiplos))
#     with st.expander("Informações sobre cor/raça"):
#         if not todos_ids or not anos_selecionados:
#             st.info("Selecione um ou mais anos para analisar a distribuição por cor/raça.")
#             return
#
#         lista_dfs_total = []
#         for id_m in todos_ids:
#             for ano in anos_selecionados:
#                 df_enem = db.obter_dados(ano, id_m)
#
#                 # CORREÇÃO: Filtra None e DataFrames vazios
#                 if df_enem is not None and not df_enem.empty:
#                     df_enem['NU_ANO'] = int(ano)
#                     lista_dfs_total.append(df_enem)
#
#         if not lista_dfs_total:
#             st.info("Nenhum dado encontrado para os filtros selecionados.")
#             return
#
#         df_total = pd.concat(lista_dfs_total, ignore_index=True)
#
#         # Mapeamento de Códigos (AJUSTE CONFORME SEUS DADOS REAIS)
#         mapeamento_cor_raca = {
#             '1': "Branca",
#             '2': "Preta",
#             '3': "Parda",
#             '4': "Amarela",
#             '5': "Indígena",
#             '0': "Não declarado"
#         }
#         coluna_cor_raca = "TP_COR_RACA"  # **VERIFIQUE O NOME DA SUA COLUNA**
#
#         # 1. Gráfico de Pizza (Total Agregado)
#         df_pizza_agregado = df_total.groupby(coluna_cor_raca).size().reset_index(name="Quantidade")
#
#         # Aplicar mapeamento
#         df_pizza_agregado["CorRaca"] = df_pizza_agregado[coluna_cor_raca].replace(mapeamento_cor_raca)
#         df_pizza_agregado["Percentual"] = (
#                     df_pizza_agregado["Quantidade"] / df_pizza_agregado["Quantidade"].sum() * 100).round(1)
#         df_pizza = df_pizza_agregado.copy()
#
#         # ----------------------------
#         # Gráfico de pizza
#         # ----------------------------
#         fig = px.pie(
#             df_pizza,
#             names="CorRaca",
#             values="Quantidade",
#             title="Percentual de inscritos por cor/raça",
#             hover_data=["Quantidade"]
#         )
#
#         # Ajustar fonte do texto dentro da pizza
#         fig.update_traces(textfont_size=14, hovertemplate="%{label}<br>Percentual: %{percent}<br>Quantidade: %{customdata[0]}", textinfo="percent+label")
#
#         # ----------------------------
#         # Mostrar no Streamlit
#         # ----------------------------
#         st.plotly_chart(fig, use_container_width=True)
#
#         data_bar = []
#         for ano in anos_selecionados:
#             df_ano = df_total[df_total['NU_ANO'] == int(ano)]
#
#             df_agregado_ano = df_ano.groupby(coluna_cor_raca).size().reset_index(name='Quantidade')
#             df_agregado_ano["Ano"] = str(ano)
#             data_bar.append(df_agregado_ano)
#
#         df_bar_total = pd.concat(data_bar, ignore_index=True)
#
#         df_bar_total["Percentual"] = df_bar_total.groupby("Ano")["Quantidade"].transform(
#             lambda x: x / x.sum() * 100).round(1)
#         df_bar_total["CorRaca"] = df_bar_total[coluna_cor_raca].replace(mapeamento_cor_raca)
#         df_count = df_bar_total.copy()
#
#         # ----------------------------
#         # Gráfico de barras agrupadas
#         # ----------------------------
#         anos_ordenados = sorted(df_count["Ano"].unique())
#         df_count["Ano"] = pd.Categorical(df_count["Ano"], categories=anos_ordenados, ordered=True)
#
#         fig = px.bar(
#             df_count,
#             x="CorRaca",         # primeiro nível
#             y="Percentual",      # eixo Y = percentual
#             color="Ano",         # segundo nível = barras lado a lado por ano
#             text="Percentual",
#             hover_data=["Quantidade"],
#             barmode="group",     # barras lado a lado
#             labels={"CorRaca": "Cor / Raça", "Percentual": "Percentual (%)", "Ano": "Ano"},
#             title="Percentual de inscritos por cor/raça e ano"
#         )
#
#         fig.update_traces(texttemplate="%{text}%", textposition="inside", textfont_size=14)
#
#         # ----------------------------
#         # Exibir no Streamlit
#         # ----------------------------
#         st.plotly_chart(fig, use_container_width=True)