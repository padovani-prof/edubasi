import streamlit as st
from paginas.enem.comparativa.graficos import grafico_internet, grafico_computador, grafico_celular
from streamlit.delta_generator import DeltaGenerator
from pandas import DataFrame

def renderizar(aba: DeltaGenerator, df: DataFrame):
    with aba:
        grafico_internet.renderizar(df)
        grafico_computador.renderizar(df)
        grafico_celular.renderizar(df)