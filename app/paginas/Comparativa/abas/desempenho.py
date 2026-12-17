import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from pandas import DataFrame

def renderizar(aba: DeltaGenerator, df: DataFrame):
    with aba:
        st.write("Content")