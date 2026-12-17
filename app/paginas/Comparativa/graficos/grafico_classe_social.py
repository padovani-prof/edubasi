import streamlit as st
import pandas as pd
import plotly.express as px
import dados.enem as db


def renderizar(df_recebido: pd.DataFrame = None):
    id_municipio_principal = db.obter_municipio_selecionado()
    ids_municipios_multiplos = db.obter_municipios_selecionados()
    anos_selecionados = db.obter_anos_selecionados()

    # União e ordenação dos municípios selecionados
    todos_ids = set([id_municipio_principal] + ids_municipios_multiplos)
    municipios_ordenados = []
    for id_m in todos_ids:
        nome = db.obter_nome_municipio(id_m)
        if nome:
            municipios_ordenados.append((nome, id_m))

    municipios_ordenados.sort(key=lambda x: x[0])
    municipios_analise = [nome for nome, id_m in municipios_ordenados]
    todos_ids_ordenados = [id_m for nome, id_m in municipios_ordenados]

    with st.expander("Informações sobre Renda (Classes Sociais)"):
        if not municipios_analise or not anos_selecionados:
            st.info("Selecione municípios e anos em 'Configurar Parâmetros' para analisar a renda.")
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
            st.warning("Nenhum dado para os filtros selecionados.")
            return

        # Mapeamento de Q006 para Classe Social (A, B, C, D, E)
        # Ajustado conforme os critérios de salários mínimos de cada época
        mapeamento_classes = {
            2018: {
                'A': 'Classe E', 'B': 'Classe E', 'C': 'Classe E', 'D': 'Classe E',
                'E': 'Classe D', 'F': 'Classe D', 'G': 'Classe D',
                'H': 'Classe C', 'I': 'Classe C', 'J': 'Classe C', 'K': 'Classe C', 'L': 'Classe C', 'M': 'Classe C',
                'N': 'Classe B', 'O': 'Classe B', 'P': 'Classe B', 'Q': 'Classe A'
            },
            2019: {
                'A': 'Classe E', 'B': 'Classe E', 'C': 'Classe E', 'D': 'Classe E',
                'E': 'Classe D', 'F': 'Classe D', 'G': 'Classe D',
                'H': 'Classe C', 'I': 'Classe C', 'J': 'Classe C', 'K': 'Classe C', 'L': 'Classe C', 'M': 'Classe C',
                'N': 'Classe B', 'O': 'Classe B', 'P': 'Classe B', 'Q': 'Classe A'
            },
            2020: {
                'A': 'Classe E', 'B': 'Classe E', 'C': 'Classe E', 'D': 'Classe E',
                'E': 'Classe D', 'F': 'Classe D', 'G': 'Classe D',
                'H': 'Classe C', 'I': 'Classe C', 'J': 'Classe C', 'K': 'Classe C', 'L': 'Classe C', 'M': 'Classe C',
                'N': 'Classe B', 'O': 'Classe B', 'P': 'Classe B', 'Q': 'Classe A'
            },
            2021: {
                'A': 'Classe E', 'B': 'Classe E', 'C': 'Classe E', 'D': 'Classe E',
                'E': 'Classe D', 'F': 'Classe D', 'G': 'Classe D',
                'H': 'Classe C', 'I': 'Classe C', 'J': 'Classe C', 'K': 'Classe C', 'L': 'Classe C', 'M': 'Classe C',
                'N': 'Classe B', 'O': 'Classe B', 'P': 'Classe B', 'Q': 'Classe A'
            },
            2022: {
                'A': 'Classe E', 'B': 'Classe E', 'C': 'Classe E', 'D': 'Classe D',
                'E': 'Classe D', 'F': 'Classe D', 'G': 'Classe D',
                'H': 'Classe C', 'I': 'Classe C', 'J': 'Classe C', 'K': 'Classe C', 'L': 'Classe C', 'M': 'Classe C',
                'N': 'Classe B', 'O': 'Classe B', 'P': 'Classe B', 'Q': 'Classe A'
            },
            2023: {
                'A': 'Classe E', 'B': 'Classe E', 'C': 'Classe E',
                'D': 'Classe D', 'E': 'Classe D', 'F': 'Classe D', 'G': 'Classe D',
                'H': 'Classe C', 'I': 'Classe C', 'J': 'Classe C', 'K': 'Classe C', 'L': 'Classe C', 'M': 'Classe C',
                'N': 'Classe B', 'O': 'Classe B', 'P': 'Classe B', 'Q': 'Classe A'
            }
        }

        cores = {"Classe A": "#5DADE2",
                 "Classe B": "#2E86C1",
                 "Classe C": "#F39C12",
                 "Classe D": "#A04000",
                 "Classe E": "#27AE60"}

        def aplicar_classe(row):
            ano = row['NU_ANO']
            letra = row['Q006']
            return mapeamento_classes.get(ano, {}).get(letra, "Não Informado")

        # Criando a nova coluna de Classe Social
        df_total['CLASSE_SOCIAL'] = df_total.apply(aplicar_classe, axis=1)

        # Ordenação correta das classes para os gráficos
        ordem_classes = ['Classe A', 'Classe B', 'Classe C', 'Classe D', 'Classe E']

        # --- GERANDO GRÁFICO PIZZA (Distribuição Geral no Período) ---
        cols = st.columns(3)
        for ix, (id_mun, nome_mun) in enumerate(zip(todos_ids_ordenados, municipios_analise)):
            if ix > 0 and ix % 3 == 0:
                cols = st.columns(3)
            with cols[ix % 3]:
                df_mun = df_total[df_total['ID_MUNICIPIO'] == id_mun]
                df_pizza = df_mun.groupby("CLASSE_SOCIAL").size().reset_index(name="Quantidade")

                fig_pie = px.pie(
                    df_pizza,
                    names='CLASSE_SOCIAL',
                    values='Quantidade',
                    title=f'Classes em {nome_mun}',
                    category_orders={"CLASSE_SOCIAL": ordem_classes},
                    color="CLASSE_SOCIAL",
                    color_discrete_map=cores
                )
                fig_pie.update_traces(textinfo='percent+label')
                st.plotly_chart(fig_pie, use_container_width=True, key=f'pie_renda_{id_mun}')

        # --- GERANDO GRÁFICO BARRAS POR CIDADE E ANO EM ABAS ---
        tabs = st.tabs(municipios_analise)
        for ix, tab in enumerate(tabs):
            with tab:
                df_mun_tab = df_total[df_total['ID_MUNICIPIO'] == todos_ids_ordenados[ix]].copy()

                # Agrupando por Ano e Classe Social
                df_agregado = df_mun_tab.groupby(['NU_ANO', 'CLASSE_SOCIAL']).size().reset_index(name='Quantidade')

                # Calculando percentual dentro de cada ano
                df_agregado["Percentual"] = df_agregado.groupby("NU_ANO")["Quantidade"].transform(
                    lambda x: x / x.sum() * 100).round(1)

                df_agregado["Ano"] = df_agregado["NU_ANO"].astype(str)

                fig_bar = px.bar(
                    df_agregado,
                    x='Ano',
                    y='Percentual',
                    color='CLASSE_SOCIAL',
                    text='Percentual',
                    title=f'Evolução em {municipios_analise[ix]}',
                    barmode='group',
                    category_orders={"CLASSE_SOCIAL": ordem_classes}
                )

                fig_bar.update_traces(
                    texttemplate="%{text}%",
                    textposition="outside")
                fig_bar.update_layout(
                    yaxis=dict(ticksuffix="%"),
                    legend_title_text='Classe Social',
                    xaxis_title='Ano',
                    yaxis_title='Percentual (%)'
                )
                st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_renda_{todos_ids_ordenados[ix]}")