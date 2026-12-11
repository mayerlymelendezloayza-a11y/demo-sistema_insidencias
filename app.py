import streamlit as st
import pandas as pd
from datetime import datetime
from servicios import cargar_todo, insertar, actualizar_incidencia, registrar_seguimiento

st.set_page_config(page_title="Sistema de Incidencias", page_icon="🛠️", layout="wide")
st.title("🛠️ Sistema de Gestión de Incidencias")
st.caption("Administración de Redes y Comunicaciones | Python + Streamlit + Supabase")

try:
    d = cargar_todo()
except Exception as e:
    st.error("No se pudo conectar con Supabase.")
    st.code(str(e))
    st.info("Ejecuta database/schema.sql y configura las credenciales.")
    st.stop()

areas, usuarios = d["areas"], d["usuarios"]
categorias, prioridades, estados = d["categorias"], d["prioridades"], d["estados"]
incidencias = d["incidencias"]

def label(lista, idcampo, nombrecampo, valor):
    x = next((r for r in lista if r[idcampo] == valor), None)
    return x[nombrecampo] if x else "—"

def df_incidencias(lista):
    return pd.DataFrame([{
        "Código":x["codigo"],"Título":x["titulo"],
        "Área":label(areas,"id_area","nombre",x.get("id_area")),
        "Categoría":label(categorias,"id_categoria","nombre",x["id_categoria"]),
        "Prioridad":label(prioridades,"id_prioridad","nombre",x["id_prioridad"]),
        "Estado":label(estados,"id_estado","nombre",x["id_estado"]),
        "Fecha":str(x["fecha_reporte"])[:10]
    } for x in lista])

menu = st.sidebar.radio("MENÚ PRINCIPAL",["Inicio","Registrar incidencia","Lista de incidencias",
    "Actualizar incidencia","Seguimiento","Usuarios","Catálogos","Reportes"])

if menu == "Inicio":
    st.subheader("Panel principal")
    a,b,c,e = st.columns(4)
    a.metric("Incidencias registradas",len(incidencias))
    pendientes = [x for x in incidencias if label(estados,"id_estado","nombre",x["id_estado"]) not in ["Resuelta","Cerrada"]]
    b.metric("Pendientes",len(pendientes)); c.metric("Usuarios",len(usuarios)); e.metric("Áreas",len(areas))
    st.subheader("Incidencias recientes")
    if incidencias: st.dataframe(df_incidencias(sorted(incidencias,key=lambda x:x["fecha_reporte"],reverse=True)[:10]),use_container_width=True,hide_index=True)
    else: st.info("Registra tu primera incidencia.")

elif menu == "Registrar incidencia":
    st.subheader("Registrar nueva incidencia")
    if not usuarios or not areas or not categorias or not prioridades or not estados:
        st.warning("Registra primero un usuario y completa los catálogos.")
    else:
        with st.form("nueva_inc",clear_on_submit=True):
            titulo=st.text_input("Título"); descripcion=st.text_area("Descripción")
            ubicacion=st.text_input("Ubicación")
            reporta=st.selectbox("Reportado por",usuarios,format_func=lambda u:f'{u["nombres"]} {u["apellidos"]}')
            area=st.selectbox("Área",areas,format_func=lambda x:x["nombre"])
            cat=st.selectbox("Categoría",categorias,format_func=lambda x:x["nombre"])
            pri=st.selectbox("Prioridad",sorted(prioridades,key=lambda x:x["nivel"]),format_func=lambda x:x["nombre"])
            estado=next((x for x in estados if x["nombre"]=="Registrada"),estados[0])
            enviar=st.form_submit_button("Registrar incidencia")
        if enviar:
            if not titulo.strip() or not descripcion.strip(): st.error("Completa el título y la descripción.")
            else:
                try:
                    codigo="INC-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f")
                    nueva=insertar("incidencias",{"codigo":codigo,"titulo":titulo.strip(),"descripcion":descripcion.strip(),
                        "ubicacion":ubicacion.strip() or None,"reportado_por":reporta["id_usuario"],
                        "id_area":area["id_area"],"id_categoria":cat["id_categoria"],
                        "id_prioridad":pri["id_prioridad"],"id_estado":estado["id_estado"]})[0]
                    registrar_seguimiento(nueva["id_incidencia"],reporta["id_usuario"],"Incidencia registrada.",None,"Registrada")
                    st.success(f"Se registró {codigo}."); st.rerun()
                except Exception as ex: st.error(str(ex))

elif menu == "Lista de incidencias":
    st.subheader("Lista de incidencias")
    if incidencias:
        df=df_incidencias(incidencias); q=st.text_input("Buscar por código, título, estado o categoría")
        if q: df=df[df.astype(str).apply(lambda col:col.str.contains(q,case=False,na=False)).any(axis=1)]
        st.dataframe(df,use_container_width=True,hide_index=True)
    else: st.info("No hay incidencias.")

elif menu == "Actualizar incidencia":
    st.subheader("Actualizar estado y asignación")
    if not incidencias: st.info("No hay incidencias para actualizar.")
    else:
        inc=st.selectbox("Incidencia",incidencias,format_func=lambda x:f'{x["codigo"]} — {x["titulo"]}')
        anterior=next((x for x in estados if x["id_estado"]==inc["id_estado"]),estados[0])
        nuevo=st.selectbox("Nuevo estado",estados,index=estados.index(anterior),format_func=lambda x:x["nombre"])
        tecnicos=[u for u in usuarios if u["rol"] in ["Técnico","Administrador"]]
        opciones=[None]+tecnicos
        asignado=st.selectbox("Asignar a",opciones,format_func=lambda u:"Sin asignar" if u is None else f'{u["nombres"]} {u["apellidos"]}')
        actor=st.selectbox("Actualizado por",usuarios,format_func=lambda u:f'{u["nombres"]} {u["apellidos"]}')
        comentario=st.text_area("Comentario")
        if st.button("Guardar actualización"):
            try:
                actualizar_incidencia(inc["id_incidencia"],{"id_estado":nuevo["id_estado"],
                    "asignado_a":asignado["id_usuario"] if asignado else None,
                    "fecha_cierre":datetime.now().isoformat() if nuevo["es_final"] else None})
                registrar_seguimiento(inc["id_incidencia"],actor["id_usuario"],comentario.strip() or "Se actualizó la incidencia.",anterior["nombre"],nuevo["nombre"])
                st.success("Incidencia actualizada."); st.rerun()
            except Exception as ex: st.error(str(ex))

elif menu == "Seguimiento":
    st.subheader("Historial de seguimiento")
    if incidencias:
        inc=st.selectbox("Selecciona incidencia",incidencias,format_func=lambda x:f'{x["codigo"]} — {x["titulo"]}')
        historial=[x for x in d["seguimientos"] if x["id_incidencia"]==inc["id_incidencia"]]
        for h in sorted(historial,key=lambda x:x["fecha"],reverse=True):
            u=next((x for x in usuarios if x["id_usuario"]==h["id_usuario"]),None)
            quien=f'{u["nombres"]} {u["apellidos"]}' if u else "Usuario"
            st.markdown(f'**{h["fecha"]} · {quien}**')
            st.write(h["comentario"])
            st.caption(f'{h.get("estado_anterior") or "—"} → {h.get("estado_nuevo") or "—"}')
            st.divider()
    else: st.info("No hay incidencias.")

elif menu == "Usuarios":
    st.subheader("Registrar usuario")
    with st.form("nuevo_usuario",clear_on_submit=True):
        n=st.text_input("Nombres"); ap=st.text_input("Apellidos"); correo=st.text_input("Correo")
        tel=st.text_input("Teléfono"); rol=st.selectbox("Rol",["Solicitante","Técnico","Administrador"])
        area=st.selectbox("Área", [None]+areas,format_func=lambda x:"Sin área" if x is None else x["nombre"])
        ok=st.form_submit_button("Guardar usuario")
    if ok:
        if not n.strip() or not ap.strip() or "@" not in correo: st.error("Completa nombres, apellidos y correo válido.")
        else:
            try:
                insertar("usuarios",{"nombres":n.strip(),"apellidos":ap.strip(),"correo":correo.strip().lower(),
                    "telefono":tel.strip() or None,"rol":rol,"id_area":area["id_area"] if area else None})
                st.success("Usuario guardado."); st.rerun()
            except Exception as ex: st.error(str(ex))
    st.dataframe(pd.DataFrame(usuarios),use_container_width=True,hide_index=True)

elif menu == "Catálogos":
    st.subheader("Administrar catálogos")
    t1,t2,t3,t4=st.tabs(["Áreas","Categorías","Prioridades","Estados"])
    with t1:
        with st.form("add_area"):
            n=st.text_input("Nombre del área"); desc=st.text_input("Descripción"); ok=st.form_submit_button("Agregar")
        if ok:
            try: insertar("areas",{"nombre":n.strip(),"descripcion":desc or None}); st.success("Área agregada."); st.rerun()
            except Exception as ex: st.error(str(ex))
        st.dataframe(pd.DataFrame(areas),use_container_width=True,hide_index=True)
    with t2:
        with st.form("add_cat"):
            n=st.text_input("Nombre de categoría"); desc=st.text_input("Descripción"); ok=st.form_submit_button("Agregar categoría")
        if ok:
            try: insertar("categorias",{"nombre":n.strip(),"descripcion":desc or None}); st.success("Categoría agregada."); st.rerun()
            except Exception as ex: st.error(str(ex))
        st.dataframe(pd.DataFrame(categorias),use_container_width=True,hide_index=True)
    with t3:
        with st.form("add_pri"):
            n=st.selectbox("Prioridad",["Baja","Media","Alta","Crítica"]); nivel={"Baja":1,"Media":2,"Alta":3,"Crítica":4}[n]
            ok=st.form_submit_button("Agregar prioridad")
        if ok:
            try: insertar("prioridades",{"nombre":n,"nivel":nivel}); st.success("Prioridad agregada."); st.rerun()
            except Exception as ex: st.error(str(ex))
        st.dataframe(pd.DataFrame(prioridades),use_container_width=True,hide_index=True)
    with t4:
        with st.form("add_estado"):
            n=st.text_input("Nombre del estado"); orden=st.number_input("Orden",min_value=1,step=1); final=st.checkbox("Estado final")
            ok=st.form_submit_button("Agregar estado")
        if ok:
            try: insertar("estados",{"nombre":n.strip(),"orden":int(orden),"es_final":final}); st.success("Estado agregado."); st.rerun()
            except Exception as ex: st.error(str(ex))
        st.dataframe(pd.DataFrame(estados),use_container_width=True,hide_index=True)

elif menu == "Reportes":
    st.subheader("Reportes")
    if incidencias:
        df=df_incidencias(incidencias); st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("Descargar CSV",df.to_csv(index=False).encode("utf-8-sig"),"reporte_incidencias.csv","text/csv")
        st.bar_chart(df["Estado"].value_counts())
        st.bar_chart(df["Prioridad"].value_counts())
    else: st.info("Todavía no hay información para reportar.")
