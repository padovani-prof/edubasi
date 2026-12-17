import streamlit as st
from paginas.enem.comparativa.graficos import inscritos_por_ano, grafico1
from streamlit.delta_generator import DeltaGenerator
from paginas import utils
import dados.enem as db
import pandas as pd
from pandas import DataFrame

def renderizar(aba: DeltaGenerator, df: DataFrame):
    def adicionar_cards(titulo: str, nomes_municipios: list, quantidades: list):
        st.write(titulo)
        cols = st.columns(min(5, len(nomes_municipios)))
        for idx, (nome, quantidade) in enumerate(zip(nomes_municipios, quantidades)):
            if idx < 5:
                with cols[idx]:
                    st.metric(nome, f"{quantidade:,.0f}".replace(",","."))
    with aba:
        id_principal = db.obter_municipio_selecionado()
        ids_multiplos = db.obter_municipios_selecionados()
        anos_selecionados = db.obter_anos_selecionados()

        todos_ids_unicos = list(set([id_principal] + ids_multiplos))
        lista_municipios = []
        for id_m in todos_ids_unicos:
            nome = db.obter_nome_municipio(id_m)
            if nome:
                lista_municipios.append((nome, id_m))

        lista_municipios.sort(key=lambda x: x[0])

        nomes = [m[0] for m in lista_municipios]
        todos_ids = [m[1] for m in lista_municipios]
        quantidades = []

        if not todos_ids or not anos_selecionados:
            st.warning("Selecione municípios e anos para ver o total de inscritos.")
            quantidades = [0 for _ in range(len(nomes))]
        else:
            for id_m in todos_ids:
                total_inscritos = 0

                df_municipio_completo = []

                for ano in anos_selecionados:
                    df_enem = db.obter_dados(ano, id_m)
                    if df_enem is not None and not df_enem.empty:
                        df_municipio_completo.append(df_enem)

                if df_municipio_completo:
                    df_final = pd.concat(df_municipio_completo, ignore_index=True)
                    total_inscritos = len(df_final)

                quantidades.append(total_inscritos)

        adicionar_cards("Inscritos gerais por município", nomes, quantidades)

        inscritos_por_ano.renderizar()
        