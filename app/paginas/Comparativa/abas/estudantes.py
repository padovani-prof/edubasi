import streamlit as st
from paginas.enem.comparativa.graficos import grafico_sexo, grafico_estado_civil, grafico_cor_raca, grafico_faixa_etaria
from streamlit.delta_generator import DeltaGenerator
from pandas import DataFrame

def renderizar(aba: DeltaGenerator, df: DataFrame):
    with aba:
        grafico_sexo.renderizar(df)
        grafico_estado_civil.renderizar(df)
        grafico_cor_raca.renderizar(df)
        grafico_faixa_etaria.renderizar(df)