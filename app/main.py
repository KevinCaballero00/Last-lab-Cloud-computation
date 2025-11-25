from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from google.cloud import firestore
import os

# Carga de variables de entorno
# PROJECT_ID: ID del proyecto de GCP donde existe Firestore
project_id = os.environ["GOOGLE_CLOUD_PROJECT"]
# DATABASE_ID: Nombre de la base de datos Firestore (db-notes)
database_id = os.environ["FIRESTORE_DATABASE"]

# Inicialización del cliente de Firestore
# Creamos el cliente de Firestore pasándole explícitamente el project_id y el database_id
db = firestore.Client(project=project_id, database=database_id)

# Configuración de la app FastAPI
app = FastAPI(title="Notas con Firestore real")

# Modelo de datos para las notas
class Note(BaseModel):
    title: str
    content: str

# Endpoint: Listar todas las notas
# Método: GET /notes
@app.get("/notes")
async def list_notes():
    # 1. Accedemos a la colección "notes"
    docs = db.collection("notes").stream()
    # 2. Convertimos cada documento en un diccionario con su ID y datos
    return [{"id": d.id, **d.to_dict()} for d in docs]

# Endpoint: Crear una nueva nota
# Método: POST /notes
@app.post("/notes")
async def create_note(note: Note):
    # 1. Validación automática por Pydantic (title y content son obligatorios)
    
    # 2. Creamos un nuevo documento con ID automático en la colección "notes"
    ref = db.collection("notes").document()

    # 3. Guardamos los datos junto con la fecha de creación del servidor
    ref.set({
        "title": note.title,
        "content": note.content,
        # SERVER_TIMESTAMP inserta la fecha/hora actual del servidor
        "created_at": firestore.SERVER_TIMESTAMP
    })

    # 4. Devolvemos el ID del documento recién creado
    return {"id": ref.id, "title": note.title, "content": note.content}

# Endpoint: Actualizar una nota existente
# Método: PUT /notes/{id}
@app.put("/notes/{id}")
async def update_note(id: str, note: Note):
    # 1. Obtenemos la referencia al documento
    ref = db.collection("notes").document(id)
    
    # 2. Verificamos si el documento existe
    doc = ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail=f"Nota con ID '{id}' no encontrada")
    
    # 3. Actualizamos los campos
    ref.update({
        "title": note.title,
        "content": note.content,
        "updated_at": firestore.SERVER_TIMESTAMP
    })
    
    # 4. Devolvemos confirmación
    return {"id": id, "title": note.title, "content": note.content, "message": "Nota actualizada exitosamente"}

# Endpoint: Eliminar una nota
# Método: DELETE /notes/{id}
@app.delete("/notes/{id}")
async def delete_note(id: str):
    # 1. Obtenemos la referencia al documento
    ref = db.collection("notes").document(id)
    
    # 2. Verificamos si el documento existe
    doc = ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail=f"Nota con ID '{id}' no encontrada")
    
    # 3. Eliminamos el documento
    ref.delete()
    
    # 4. Devolvemos confirmación
    return {"id": id, "message": "Nota eliminada exitosamente"}

# Endpoint: Obtener una nota específica (opcional pero útil)
# Método: GET /notes/{id}
@app.get("/notes/{id}")
async def get_note(id: str):
    # 1. Obtenemos la referencia al documento
    ref = db.collection("notes").document(id)
    
    # 2. Obtenemos el documento
    doc = ref.get()
    
    # 3. Verificamos si existe
    if not doc.exists:
        raise HTTPException(status_code=404, detail=f"Nota con ID '{id}' no encontrada")
    
    # 4. Devolvemos el documento
    return {"id": doc.id, **doc.to_dict()}