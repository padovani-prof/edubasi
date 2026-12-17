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

    with st.expander("Informações sobre Telefone Celular"):
        if not municipios_analise or not anos_selecionados:
            st.info("Selecione municípios e anos para analisar a distribuição por celular.")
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

#================================== Filtragem ==================================

        if df_total.empty:
            st.warning("Nenhum dado para os filtros selecionados.")
            return

        mapeamento_celular = {
            'A': 'Não.',
            'B': 'Sim, um.',
            'C': 'Sim, dois.',
            'D': 'Sim, três.',
            'E': 'Sim, quatro ou mais.'
        }

        cores = {
            'Não.': '#FEF9E7',
            'Sim, um.': '#F9E79F',
            'Sim, dois.': '#F4D03F',
            'Sim, três.': '#D4AC0D',
            'Sim, quatro ou mais.': '#B7950B'
        }

        # GERANDO GRÁFICO PIZZA POR CIDADE
        cols = st.columns(3)
        for ix, (id_mun, nome_mun) in enumerate(zip(todos_ids_ordenados, municipios_analise)):
            if ix > 0 and ix % 3 == 0:
                cols = st.columns(3)
            with cols[ix % 3]:
                df_mun = df_total[df_total['ID_MUNICIPIO'] == id_mun]
                df_pizza = df_mun.groupby("Q022").size().reset_index(name="Quantidade")
                df_pizza["Celular"] = df_pizza["Q022"].replace(mapeamento_celular)

                fig_pie = px.pie(
                    df_pizza,
                    names='Celular',
                    values='Quantidade',
                    title=f'Situação de Telefone Celular em {nome_mun}',
                    color='Celular',
                    color_discrete_map=cores,
                    category_orders={'Celular': list(cores.keys())}
                )

                fig_pie.update_traces(
                    textinfo='percent+label',
                    textfont_size=14,
                    sort=False,
                    hovertemplate="<b>%{label}</b><br>Quantidade: %{value}<br>Percentual: %{percent}<extra></extra>"
                )
                st.plotly_chart(fig_pie, use_container_width=True, key=f'pie_celular_{id_mun}')

        # GERANDO GRÁFICO BARRAS POR CIDADE E ANO EM ABAS
        tabs = st.tabs(municipios_analise)
        for ix, tab in enumerate(tabs):
            with tab:
                df_mun_tab = df_total[df_total['ID_MUNICIPIO'] == todos_ids_ordenados[ix]].copy()
                df_agregado = df_mun_tab.groupby(['NU_ANO', 'Q022']).size().reset_index(
                    name='Quantidade')
                df_agregado["Percentual"] = df_agregado.groupby("NU_ANO")["Quantidade"].transform(
                    lambda x: x / x.sum() * 100).round(1)
                df_agregado["Celular"] = df_agregado["Q022"].replace(mapeamento_celular)
                df_agregado["Ano"] = df_agregado["NU_ANO"].astype(str)

                fig_bar = px.bar(
                    df_agregado,
                    x='Ano',
                    y='Percentual',
                    color='Celular',
                    text='Percentual',
                    title=f'Evolução em {municipios_analise[ix]}',
                    barmode='group',
                    color_discrete_map=cores,
                    category_orders={'Celular': list(cores.keys())}
                )

                fig_bar.update_traces(texttemplate="%{text}%", textposition="outside", hovertemplate="<b>Ano:</b> %{x}<br><b>Categoria:</b> %{fullData.name}<br><b>Percentual:</b> %{y}%<extra></extra>")
                st.plotly_chart(fig_bar, use_container_width=True, key=f"bar_celular_{todos_ids_ordenados[ix]}")