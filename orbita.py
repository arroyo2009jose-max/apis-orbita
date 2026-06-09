#IMPORTACIONES
from flask import Flask, request, jsonify
from pymongo import MongoClient
from bson.objectid import ObjectId
from bson.errors import InvalidId
app = Flask(__name__)
cliente = MongoClient("mongodb://localhost:27017/")
#-----------------------------------------------------------
#COLECCIONES
db = cliente["orbita"]
coleccion_diarios = db["diarios"]
coleccion_materias = db["materias"]
coleccion_tareas = db["tareas"]
coleccion_usuarios = db["usuarios"]
#--------------------------------------------------------------------------------------------------------------
#GRUPOS Y SUS MATERIAS
# 2DO SEMESTRE
admin_2a = ["Sociales II", "Proced Adtiv", "C Digital II", "Inglés II", "P Mat II", "C Naturales", "Gestiona Doc", "Len y Com II", "Tutoría"]
conta_2a = ["Inglés II", "Sociales II", "C Naturales", "Info Financi", "P Mat II", "C Digital II", "Op Contables", "Len y Com II", "Tutoría"]
elect_2a = ["P Mat II", "C Naturales", "RLC", "Semiconducto", "C Digital II", "Inglés II", "Len y Com II", "Sociales II", "Tutoría"]
proga_2a = ["P Mat II", "C Digital II", "Codifica sof", "Inglés II", "Len y Com II", "C Naturales", "Sociales II", "Implementa S", "Diseña sofwa", "Tutoría"]
admin_2b = ["Gestiona Doc", "Proced Adtiv", "C Naturales", "P Mat II", "Inglés II", "Len y Com II", "Sociales II", "C Digital II", "Tutoría"]
progra_2b = ["Diseña sofwa", "P Mat II", "Codifica sof", "Inglés II", "C Naturales", "Sociales II", "Implementa S", "Len y Com II", "Tutoría"]
# 4TO SEMESTRE
admin_4a = ["Procesos Ca", "Promueve Tra", "C Histórica", "Inglés IV", "TS Mate 1", "R Químicas", "C Soc III", "Tutoría"]
admin_4b = ["Promueve Tra", "R Químicas", "Procesos Ca", "C Histórica", "TS Mate 1", "Inglés IV", "C Soc III", "Tutoría"]
conta_4a = ["TS Mate 1", "DCFP Físicas", "DCFP Morales", "C Histórica", "C Soc III", "R Químicas", "Inglés IV", "Tutoría"]
elect_4a = ["R Químicas", "Potencia", "C Histórica", "C Soc III", "TS Mate 1", "PLC", "Inglés IV", "Tutoría"]
progra_4a = ["C Histórica", "No relaciona", "Relacionales", "TS Mate 1", "C Soc III", "R Químicas", "Inglés IV", "Tutoría"]
progra_4b = ["Relacionales", "TS Mate 1", "C Soc III", "R Químicas", "C Histórica", "No relaciona", "Inglés IV", "Tutoría"]
# 6TO SEMESTRE
admin_6a = ["Organis. EyP", "Mat y Ener", "Human. III", "Nóm Ordinari", "Nóm Extraord", "TS Matemátic", "C. Hist. III", "Tutoría"]
admin_6b = ["Human. III", "Organis. EyP", "Nóm Ordinari", "C. Hist. III", "Mat y Ener", "Nóm Extraord", "TS Matemátic", "Tutoría"]
conta_6a = ["Organis. EyP", "C. Hist. III", "Mat y Ener", "V inf. cont.", "TS Matemátic", "Ctas x Cob", "Human. III", "Tutoría"]
elect_6a = ["S. Domóticos", "Human. III", "S Automatiza", "C. Hist. III", "TS Matemátic", "Mat y Ener", "Organis. EyP", "Tutoría"]
progra_6a = ["Impl Aplicac", "TS Matemátic", "Mat y Ener", "Human. III", "Organis. EyP", "Dis Aplicaci", "C. Hist. III", "Tutoría"]
progra_6b = ["Human. III", "Organis. EyP", "C. Hist. III", "Dis Aplicaci", "Impl Aplicac", "Mat y Ener", "TS Matemátic", "Tutoría"]
#DICCIONARIO DE GRUPOS
grupos = {
    "admin_2a": admin_2a, "conta_2a": conta_2a, "elect_2a": elect_2a,
    "proga_2a": proga_2a, "admin_2b": admin_2b, "progra_2b": progra_2b,
    "admin_4a": admin_4a, "admin_4b": admin_4b, "conta_4a": conta_4a,
    "elect_4a": elect_4a, "progra_4a": progra_4a, "progra_4b": progra_4b,
    "admin_6a": admin_6a, "admin_6b": admin_6b, "conta_6a": conta_6a,
    "elect_6a": elect_6a, "progra_6a": progra_6a, "progra_6b": progra_6b,
}
#--------------------------------------------------------------------------------------------------------------
#                                                   USUARIOS
#--------------------------------------------------------------------------------------------------------------
# CREAR USUARIO
#--------------------------------------------------------------------------------------------------------------
@app.route("/singup", methods=["POST"])
def crear_usuario():

    datos = request.json

# ASIGNACIÓN DE MATERIAS
#CORREGIR
#PROBAR

    if (
        datos and
        datos.get("nombre") and
        datos.get("correo") and
        datos.get("contraseña") and
        datos.get("grupo") and
        datos.get("descripcion") and
        datos.get("foto_perfil")
    ):

        grupo = datos.get("grupo")

        # AGREGAR LIST
        materias = grupos.get(grupo, [])
        datos["materias"] = list(materias)

        resultado = coleccion_usuarios.insert_one(datos)
        id_usuario = str(resultado.inserted_id)

        return jsonify({
            "mensaje": "Usuario agregado",
            "id_usuario": id_usuario
        }), 201

    else:
        return jsonify({
            "mensaje": "El usuario no fue agregado correctamente"
        }), 400

#--------------------------------------------------------------------------------------------------------------
# OBTENER DATOS DEL USUARIO
#--------------------------------------------------------------------------------------------------------------
@app.route("/usuario/<id_usuario>", methods=["GET"])
def obtener_usuario(id_usuario):
    
    usuario = []
    datos = coleccion_usuarios.find_one({"_id": ObjectId(id_usuario)})
    
    usuario.append({
    "id_usuario": str(datos["_id"]),
    "nombre": datos["nombre"],
    "correo": datos["correo"],
    "grupo": datos["grupo"],
    "descripcion": datos["descripcion"],
    "foto_perfil": datos["foto_perfil"]       
    })

    return jsonify({"datos":usuario})

#--------------------------------------------------------------------------------------------------------------
# LOGIN DE USUARIO
#--------------------------------------------------------------------------------------------------------------
@app.route("/login", methods=["POST"])
def validar_usuario():
    datos = request.json
    correo = datos.get("correo")
    contraseña = datos.get("contraseña")

    usuario = coleccion_usuarios.find_one({
        "correo": correo,
        "contraseña": contraseña
        
    })
    if usuario:
        id_usuario = str(usuario.get("_id"))
        return jsonify({"mensaje": "Sesión iniciada correctamente", "id_usuario": id_usuario}), 200
    else:
        return jsonify({"mensaje": "Error: Usuario no encontrado o contraseña incorrecta"}), 401


#--------------------------------------------------------------------------------------------------------------
# ACTUALIZAR USUARIO
#--------------------------------------------------------------------------------------------------------------

@app.route("/usuario/actualizar/<id_usuario>", methods=["PUT"])
def actualizar_usuario(id_usuario):

    datos = request.json

    try:
        oid = ObjectId(id_usuario)
    except InvalidId:
        return jsonify({"mensaje": "ID inválido"}), 400

    if datos:
        resultado = coleccion_usuarios.update_one(
            {"_id": oid},
            {
                "$set": datos
            }
        )

        if resultado.matched_count == 0:
            return jsonify({"mensaje": "Usuario no encontrado"}), 404

        return jsonify({"mensaje": "Perfil actualizado"})
    else:
        return jsonify({"mensaje":"Usuario no encontrado, no es posible actualizar"})

#--------------------------------------------------------------------------------------------------------------
#                                                   DIARIOS
#--------------------------------------------------------------------------------------------------------------
# CREAR DIARIOS
#--------------------------------------------------------------------------------------------------------------
@app.route("/diarios", methods=["POST"])
def crear_diario():

    datos = request.json

    
    resultado = coleccion_diarios.insert_one(datos)
    id_diario = str(resultado.inserted_id)

    if resultado.inserted_id:
        return jsonify({"mensaje": "Diario agregado", "id_diario": id_diario}), 201
    else:
        return jsonify({"mensaje":"No se insertaron los datos correctamente"})


#--------------------------------------------------------------------------------------------------------------
# OBTENER DIARIOS
#--------------------------------------------------------------------------------------------------------------
@app.route("/diarios/<id_usuario>", methods=["GET"])
def obtener_diarios(id_usuario):
    diarios = []

    for diario in coleccion_diarios.find({"id_usuario": id_usuario}):

        diarios.append({

            "id_diario": str(diario["_id"]),
            "nombre": diario["nombre"],
            "texto": diario["texto"],
            "mood": diario["mood"],
            "fecha": diario["fecha"]        })
    if diarios:
        return jsonify({"diarios":diarios})
    else:
        return jsonify({"mensaje": "No se encontraron diarios"})
 
 
#--------------------------------------------------------------------------------------------------------------
# ACTUALIZAR DIARIO
#--------------------------------------------------------------------------------------------------------------
@app.route("/diarios/actualizar/<id_diario>", methods=["PUT"])
def actualizar_diario(id_diario):

    datos = request.json

    resultado= coleccion_diarios.update_one({"_id": ObjectId(id_diario)},
        {
            "$set": datos
        }

    )
    if resultado.modified_count > 0:
        return jsonify({"mensaje": "Diario actualizado"}), 200
    else:
        return jsonify({"mensaje": "No fue posible actualizar el diario"})

 
#--------------------------------------------------------------------------------------------------------------
# ELIMINAR DIARIO
#--------------------------------------------------------------------------------------------------------------
@app.route("/diarios/eliminar/<id_diario>", methods=["DELETE"])
def eliminar_diario(id_diario):

    resultado = coleccion_diarios.delete_one({"_id": ObjectId(id_diario)})

    if resultado.deleted_count > 0:
        return jsonify({"mensaje": "Diario eliminado correctamente"}), 200 
    else:
        return jsonify({"mensaje": "El diario no fue eliminado correctamente, id incorrecto"})



#--------------------------------------------------------------------------------------------------------------
#                                                   TAREAS
#--------------------------------------------------------------------------------------------------------------
# CREAR TAREA
#--------------------------------------------------------------------------------------------------------------
@app.route("/tareas", methods=["POST"])
def crear_tarea():

    datos = request.json

    resultado = coleccion_tareas.insert_one(datos)
    id_tarea = str(resultado.inserted_id)
    
    if resultado.inserted_id:
        return jsonify({"mensaje": "Tarea agregada", "id_tarea": id_tarea}), 201
    else:
        return jsonify({"mensaje": "La tarea no fue agregada correctamente"}), 400


#--------------------------------------------------------------------------------------------------------------
# OBTENER TAREAS
#--------------------------------------------------------------------------------------------------------------
@app.route("/tareas/<id_usuario>", methods=["GET"])
def obtener_tareas(id_usuario):

    usuario = coleccion_usuarios.find_one({"_id": ObjectId(id_usuario)})
    if usuario:

        materias = coleccion_usuarios.find_one({"_id": ObjectId(id_usuario)})["materias"]

        # 1 Crear una casilla por cada materia 
        tareas = {}
        for materia in materias:
            tareas[materia] = {"materia": materia, "tareas": []}

        # 2 Poner cada tarea en la casilla de su materia
        for tarea in coleccion_tareas.find({"id_usuario": id_usuario}):
            nombre_materia = tarea["materia"]
            if nombre_materia in tareas:
                tareas[nombre_materia]["tareas"].append({
                    "id_tarea": str(tarea["_id"]),
                    "nombre": tarea["nombre"],
                    "texto": tarea["texto"],
                    "materia": tarea["materia"],
                    "prioridad": tarea["prioridad"],
                    "hecho": tarea["hecho"],
                    "fecha": tarea["fecha"]

                })

        # 3 Devolver valores
        return jsonify(list(tareas.values()))
    else:
        return jsonify({"mensaje":"Usuario no reconocido"})

#--------------------------------------------------------------------------------------------------------------
# ACTUALIZAR TAREA
#--------------------------------------------------------------------------------------------------------------
@app.route("/tareas/actualizar/<id_tarea>", methods=["PUT"])
def actualizar_tarea(id_tarea):

    datos = request.json

    resultado= coleccion_tareas.update_one({"_id": ObjectId(id_tarea)},
        {
            "$set": datos
        }

        )
    if resultado.modified_count > 0:
        return jsonify({"mensaje": "Tarea actualizada"})
    else:
        return jsonify({"mensaje":"La tarea no fue actualizada correctamente"})

 
#--------------------------------------------------------------------------------------------------------------
# ELIMINAR TAREA
#--------------------------------------------------------------------------------------------------------------
@app.route("/tareas/eliminar/<id_tarea>", methods=["DELETE"])
def eliminar_tarea(id_tarea):

    resultado = coleccion_tareas.delete_one({"_id": ObjectId(id_tarea)})
    
    if resultado.deleted_count > 0:
        return jsonify({"mensaje": "Tarea eliminada correctamente"}), 200 
    else:
        return jsonify({"mensaje":"La tarea no fue eliminada correctamente"})


#--------------------------------------------------------------
# CORRER APP
#--------------------------------------------------------------
app.run(
    host="0.0.0.0",
    port=5000,
    debug=True
)