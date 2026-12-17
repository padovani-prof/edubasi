import streamlit as st
import dados.enem as db
import pandas as pd

from paginas.enem.gerais import cabecalho
from paginas.enem.gerais.filtros import completo as filtro
from pandas import DataFrame

from .abas import (
    inscritos,
    estudantes,
    escolas,
    renda,
    tecnologia,
    desempenho,
)

def renderizar():
    cabecalho.renderizar("Perspectiva Comparativa")
    df = None
    df = filtro.renderizar(df)
        
    gerar_abas([
        ("📝Inscritos", inscritos), 
        ("🧑‍🎓Estudantes", estudantes),
        ("🏫Escolas", escolas),
        ("💰Renda", renda),
        ("💻Tecnologia", tecnologia),
        ("🎓Desempenho", desempenho),
    ], df)

    return df
                
def gerar_abas(abas_list: list, df: DataFrame):
    abas = st.tabs([nome for nome, _ in abas_list])
    for idx, (nome, script) in enumerate(abas_list):
        script.renderizar(abas[idx], df)
