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

    with st.expander("Informações sobre estado civil"):
        if not todos_ids or not anos_selecionados:
            st.info("Selecione um ou mais anos para analisar a distribuição por estado civil.")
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

        mapeamento_estado_civil = {
            '0': "Não Informado", '1': "Solteiro(a)", '2': "Casado(a)", '3': "Divorciado(a)", '4': "Viúvo(a)"
        }
        cores = {"Solteiro(a)": "#5DADE2",
                 "Casado(a)": "#2E86C1",
                 "Divorciado(a)": "#F39C12",
                 "Viúvo(a)": "#A04000",
                 "Não Informado": "#D5DBDB"}

        # --- LÓGICA DE PIZZAS POR CIDADE (COPIADA DO GRAFICO 2) ---
        cols = st.columns(3)
        for ix, (id_mun, nome_mun) in enumerate(zip(todos_ids_ordenados, municipios_analise)):
            if ix > 0 and ix % 3 == 0:
                cols = st.columns(3)
            with cols[ix % 3]:
                df_mun = df_total[df_total['ID_MUNICIPIO'] == id_mun]
                df_pizza = df_mun.groupby("TP_ESTADO_CIVIL").size().reset_index(name="Quantidade")
                df_pizza["EstadoCivil"] = df_pizza["TP_ESTADO_CIVIL"].replace(mapeamento_estado_civil)

                fig_pie = px.pie(
                    df_pizza,
                    names="EstadoCivil",
                    values="Quantidade",
                    title=nome_mun,
                    color="EstadoCivil",
                    color_discrete_map=cores)
                fig_pie.update_traces(textinfo="percent", textposition="inside", textfont_size=20)
                st.plotly_chart(fig_pie, use_container_width=True, key=f"pie_ec_{id_mun}")

        # --- GRÁFICO DE BARRAS POR ANO (EM TABS) ---
        tabs = st.tabs(municipios_analise)
        for ix, tab in enumerate(tabs):
            with tab:
                df_mun_tab = df_total[df_total['ID_MUNICIPIO'] == todos_ids_ordenados[ix]].copy()
                df_agregado = df_mun_tab.groupby(['NU_ANO', 'TP_ESTADO_CIVIL']).size().reset_index(name='Quantidade')
                df_agregado["Percentual"] = df_agregado.groupby("NU_ANO")["Quantidade"].transform(
                    lambda x: x / x.sum() * 100).round(1)
                df_agregado["EstadoCivil"] = df_agregado["TP_ESTADO_CIVIL"].replace(mapeamento_estado_civil)
                df_agregado["Ano"] = df_agregado["NU_ANO"].astype(str)

                fig_bar = px.bar(
                    df_agregado,
                    x="Ano",
                    y="Percentual",
                    color="EstadoCivil",
                    text="Percentual",
                    title=f"Evolução em {municipios_analise[ix]}",
                    color_discrete_map=cores)
                fig_bar.update_traces(texttemplate="%{text}%", textposition="inside")
                fig_bar.update_layout(barmode="stack")
                st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_ec_{todos_ids_ordenados[ix]}")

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
#
#     municipios_info = []
#     for id_m in todos_ids:
#         nome = db.obter_nome_municipio(id_m)
#         if nome:
#             municipios_info.append((nome, id_m))
#     municipios_info.sort(key=lambda x: x[0])
#
#     with st.expander("Informações sobre estado civil"):
#         if not todos_ids or not anos_selecionados:
#             st.info("Selecione um ou mais anos para analisar a distribuição por estado civil.")
#             return
#
#         lista_dfs_total = []
#         for id_m in todos_ids:
#             for ano in anos_selecionados:
#                 df_enem = db.obter_dados(ano, id_m)
#
#                 if df_enem is not None and not df_enem.empty:
#                     df_enem['NU_ANO'] = int(ano)
#                     df_enem['ID_MUNICIPIO'] = id_m
#                     lista_dfs_total.append(df_enem)
#
#         if not lista_dfs_total:
#             st.info("Nenhum dado encontrado para os filtros selecionados.")
#             return
#
#         df_total = pd.concat(lista_dfs_total, ignore_index=True)
#
#         mapeamento_estado_civil = {
#             '1': "Solteiro(a)",
#             '2': "Casado(a)",
#             '3': "Divorciado(a)",
#             '4': "Viúvo(a)"
#         }
#         COLUNA_ESTADO_CIVIL = "TP_ESTADO_CIVIL"
#
#         # 1. Gráfico de Pizza
#         df_pizza_agregado = df_total.groupby(COLUNA_ESTADO_CIVIL).size().reset_index(name="Quantidade")
#         df_pizza_agregado["EstadoCivil"] = df_pizza_agregado[COLUNA_ESTADO_CIVIL].replace(mapeamento_estado_civil)
#         df_pizza_agregado["Percentual"] = (
#                     df_pizza_agregado["Quantidade"] / df_pizza_agregado["Quantidade"].sum() * 100).round(1)
#         df_pizza = df_pizza_agregado.copy()
#
#         # 2. Gráfico de Barras (Por Ano)
#         data_bar = []
#         for ano in anos_selecionados:
#             df_ano = df_total[df_total['NU_ANO'] == int(ano)]
#
#             df_agregado_ano = df_ano.groupby(COLUNA_ESTADO_CIVIL).size().reset_index(name='Quantidade')
#             df_agregado_ano["Ano"] = str(ano)
#             data_bar.append(df_agregado_ano)
#
#         df_bar_total = pd.concat(data_bar, ignore_index=True)
#
#         df_bar_total["Percentual"] = df_bar_total.groupby("Ano")["Quantidade"].transform(
#             lambda x: x / x.sum() * 100).round(1)
#         df_bar_total["EstadoCivil"] = df_bar_total[COLUNA_ESTADO_CIVIL].replace(mapeamento_estado_civil)
#         df_bar = df_bar_total.copy()
#
#         # ----------------------------
#         # Definir cores consistentes
#         # ----------------------------
#         cores = {
#             "Solteiro(a)": "#83C9FF",
#             "Casado(a)": "#0068C9",
#             "Divorciado(a)": "#FF9F1C",
#             "Viúvo(a)": "#FF5C5C"
#         }
#
#         # ----------------------------
#         # Criar layout com duas colunas
#         # ----------------------------
#         col1, col2 = st.columns(2)
#
#         # ----------------------------
#         # Coluna 1: gráfico de pizza
#         # ----------------------------
#         with col1:
#             fig_pie = px.pie(
#                 df_pizza,
#                 names="EstadoCivil",
#                 values="Quantidade",
#                 title="Percentual de inscritos por estado civil",
#                 color="EstadoCivil",
#                 color_discrete_map=cores,
#                 labels={"EstadoCivil": "Estado Civil"}
#             )
#             fig_pie.update_traces(
#                 textinfo="percent",
#                 hoverinfo='label+percent+value',
#                 textfont_size=14,
#                 textposition="inside"
#             )
#             st.plotly_chart(fig_pie, use_container_width=True)
#
#         # ----------------------------
#         # Coluna 2: gráfico de barras empilhadas
#         # ----------------------------
#         with col2:
#             fig_bar = px.bar(
#                 df_bar,
#                 x="Ano",
#                 y="Percentual",
#                 color="EstadoCivil",
#                 text="Percentual",
#                 hover_data=["Quantidade"],
#                 title="Percentual de inscritos por estado civil por ano",
#                 color_discrete_map=cores,
#                 labels={"EstadoCivil": "Estado Civil"}
#             )
#             fig_bar.update_traces(
#                 texttemplate="%{text}%",
#                 textposition="inside",
#                 textfont_size=14
#             )
#             fig_bar.update_layout(barmode="stack", yaxis_title="Percentual (%)")
#             st.plotly_chart(fig_bar, use_container_width=True)
