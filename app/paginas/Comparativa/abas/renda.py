import streamlit as st
from paginas.enem.comparativa.graficos import grafico_classe_social, grafico_faixa_renda
from streamlit.delta_generator import DeltaGenerator
from pandas import DataFrame

def renderizar(aba: DeltaGenerator, df: DataFrame):
    with aba:
        grafico_classe_social.renderizar(df)
        grafico_faixa_renda.renderizar(df)