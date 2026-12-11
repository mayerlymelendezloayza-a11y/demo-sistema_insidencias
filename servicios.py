import streamlit as st
from supabase import create_client

@st.cache_resource
def cliente():
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_KEY", "")
    if not url or not key:
        raise RuntimeError("Faltan SUPABASE_URL y SUPABASE_KEY en .streamlit/secrets.toml o Streamlit Cloud > Settings > Secrets.")
    return create_client(url, key)

def leer(tabla):
    return cliente().table(tabla).select("*").execute().data or []

def cargar_todo():
    nombres = ["areas","usuarios","categorias","prioridades","estados","incidencias","seguimientos"]
    return {n: leer(n) for n in nombres}

def insertar(tabla, datos):
    return cliente().table(tabla).insert(datos).execute().data

def actualizar_incidencia(id_inc, datos):
    return cliente().table("incidencias").update(datos).eq("id_incidencia",id_inc).execute()

def registrar_seguimiento(id_inc,id_usuario,comentario,antes=None,despues=None):
    return insertar("seguimientos", {"id_incidencia":id_inc,"id_usuario":id_usuario,
        "comentario":comentario,"estado_anterior":antes,"estado_nuevo":despues})
