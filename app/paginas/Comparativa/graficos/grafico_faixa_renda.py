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

    with st.expander("Informações sobre Faixa de Renda"):
        if not municipios_analise or not anos_selecionados:
            st.info("Selecione municípios e anos para analisar a distribuição por faixa de renda.")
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

        # Dicionário Simplificado Escrito por Extenso
        mapeamento_renda = {
            'A': 'Nenhuma renda',
            'B': 'Até 1 Salário Mínimo',
            'C': 'De 1 a 1,5 Salário Mínimo',
            'D': 'De 1,5 a 2 Salários Mínimos',
            'E': 'De 2 a 2,5 Salários Mínimos',
            'F': 'De 2,5 a 3 Salários Mínimos',
            'G': 'De 3 a 4 Salários Mínimos',
            'H': 'De 4 a 5 Salários Mínimos',
            'I': 'De 5 a 6 Salários Mínimos',
            'J': 'De 6 a 7 Salários Mínimos',
            'K': 'De 7 a 8 Salários Mínimos',
            'L': 'De 8 a 9 Salários Mínimos',
            'M': 'De 9 a 10 Salários Mínimos',
            'N': 'De 10 a 12 Salários Mínimos',
            'O': 'De 12 a 15 Salários Mínimos',
            'P': 'De 15 a 20 Salários Mínimos',
            'Q': 'Mais de 20 Salários Mínimos'
        }

        # Aplicando o mapeamento na coluna Q006
        df_total['Faixa de Renda'] = df_total['Q006'].map(mapeamento_renda)

        # Gerando abas por município
        tabs = st.tabs(municipios_analise)
        for ix, tab in enumerate(tabs):
            with tab:
                id_mun_aba = todos_ids_ordenados[ix]
                nome_mun_aba = municipios_analise[ix]

                df_mun = df_total[df_total['ID_MUNICIPIO'] == id_mun_aba].copy()

                if df_mun.empty:
                    st.info(f"Sem dados para {nome_mun_aba}.")
                    continue

                # Agrupamento por Ano e Faixa de Renda
                df_agrupado = df_mun.groupby(['NU_ANO', 'Faixa de Renda']).size().reset_index(name='Quantidade')

                # Cálculo do percentual por ano
                df_agrupado["Percentual"] = df_agrupado.groupby("NU_ANO")["Quantidade"].transform(
                    lambda x: x / x.sum() * 100).round(1)

                df_agrupado["Percentual_Acumulado"] = df_agrupado.groupby("NU_ANO")["Percentual"].cumsum().round(1)

                df_agrupado["Ano"] = df_agrupado["NU_ANO"].astype(str)

                # Ordem das fatias baseada na hierarquia das letras A-Q
                ordem_hierarquia = list(mapeamento_renda.values())

                # Gráfico de barras empilhadas
                fig_bar = px.bar(
                    df_agrupado,
                    x="Ano",
                    y="Percentual",
                    color="Faixa de Renda",
                    text="Percentual",
                    title=f"Distribuição por Faixa de Renda em {nome_mun_aba}",
                    barmode="stack",  # Barras empilhadas conforme solicitado
                    category_orders={"Faixa de Renda": ordem_hierarquia},
                    color_discrete_sequence=px.colors.sequential.RdBu_r,
                    custom_data = ["Percentual_Acumulado", "Quantidade"]
                )

                fig_bar.update_traces(
                    texttemplate="%{y: .1f}%",
                    textposition="inside",
                    textfont_size=12,
                    hovertemplate=(
                            "<b>Faixa:</b> %{fullData.name}<br>" +
                            "<b>Ano:</b> %{x}<br>" +
                            "<b>Percentual:</b> %{y:.1f}%<br>" +
                            "<b>Acumulado:</b> %{customdata[0]:.1f}%<br>" +
                            "<b>Quantidade:</b> %{customdata[1]}" +
                            "<extra></extra>"
                    )
                )

                fig_bar.update_layout(
                    yaxis=dict(ticksuffix="%", range=[0, 100]),
                    yaxis_title="Proporção (%)",
                    xaxis_title="Ano",
                    legend_title_text='Faixa de Renda',
                    hovermode="closest"
                )

                st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_renda_sm_{id_mun_aba}")