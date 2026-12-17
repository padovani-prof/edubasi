import streamlit as st
from paginas.enem.comparativa.graficos import grafico_administracao, grafico_localidade, grafico_tipo_ensino
from streamlit.delta_generator import DeltaGenerator
from pandas import DataFrame

def renderizar(aba: DeltaGenerator, df: DataFrame):
    with aba:
        grafico_administracao.renderizar(df)
        grafico_localidade.renderizar(df)
        grafico_tipo_ensino.renderizar(df)