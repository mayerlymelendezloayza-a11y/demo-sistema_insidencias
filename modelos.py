# Estructura de las siete tablas del sistema de incidencias.
TABLAS = {
 "areas": ["id_area","nombre","descripcion","activo"],
 "usuarios": ["id_usuario","nombres","apellidos","correo","telefono","rol","id_area","activo"],
 "categorias": ["id_categoria","nombre","descripcion","activo"],
 "prioridades": ["id_prioridad","nombre","nivel"],
 "estados": ["id_estado","nombre","orden","es_final"],
 "incidencias": ["id_incidencia","codigo","titulo","descripcion","ubicacion","fecha_reporte",
                 "fecha_cierre","reportado_por","asignado_a","id_area","id_categoria","id_prioridad","id_estado"],
 "seguimientos": ["id_seguimiento","id_incidencia","id_usuario","comentario","estado_anterior","estado_nuevo","fecha"]
}
