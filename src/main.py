from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from js import Uint8Array, Object
from pyodide.ffi import to_js
import uuid

app = FastAPI(title="Cloudflare Workers Notes API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class NoteCreate(BaseModel):
    title: str
    content: str
    media_url: Optional[str] = None
    media_type: Optional[str] = None

@app.get("/notes")
async def get_notes(request: Request):
    env = request.scope["env"]
    db = env.DB
    results = await db.prepare(
        "SELECT id, title, content, media_url, media_type, created_at FROM notes ORDER BY id DESC"
    ).all()
    return results.results

@app.post("/notes")
async def create_note(request: Request, note: NoteCreate):
    env = request.scope["env"]
    db = env.DB
    await db.prepare(
        "INSERT INTO notes (title, content, media_url, media_type) VALUES (?, ?, ?, ?)"
    ).bind(note.title, note.content, note.media_url, note.media_type).run()
    return {"message": "Note created successfully"}

@app.delete("/notes/{note_id}")
async def delete_note(request: Request, note_id: int):
    env = request.scope["env"]
    db = env.DB
    bucket = env.BUCKET
    
    # Check if there is an associated media file
    row_js = await db.prepare(
        "SELECT media_url FROM notes WHERE id = ?"
    ).bind(note_id).first()
    
    if row_js:
        media_url = row_js.get("media_url") if isinstance(row_js, dict) else getattr(row_js, "media_url", None)
        if media_url:
            try:
                await bucket.delete(media_url)
            except Exception as e:
                # Log but continue to ensure the note is deleted from the DB
                print(f"Error deleting file from R2: {str(e)}")
                
    await db.prepare("DELETE FROM notes WHERE id = ?").bind(note_id).run()
    return {"message": f"Note {note_id} deleted successfully"}

@app.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    env = request.scope["env"]
    bucket = env.BUCKET
    
    file_bytes = await file.read()
    file_extension = file.filename.split(".")[-1] if "." in file.filename else ""
    
    unique_filename = f"{uuid.uuid4().hex}"
    if file_extension:
        unique_filename += f".{file_extension}"
        
    content_type = file.content_type or "application/octet-stream"
    
    js_options = to_js(
        {"httpMetadata": {"contentType": content_type}},
        dict_converter=Object.fromEntries
    )
    # Put into R2 bucket
    await bucket.put(
        unique_filename,
        file_bytes,
        js_options
    )
    
    media_type = "image"
    if content_type.startswith("video/"):
        media_type = "video"
        
    return {
        "filename": unique_filename,
        "media_type": media_type,
        "content_type": content_type
    }

@app.get("/files/{filename}")
async def get_file(request: Request, filename: str):
    env = request.scope["env"]
    bucket = env.BUCKET
    
    obj = await bucket.get(filename)
    if obj is None:
        raise HTTPException(status_code=404, detail="File not found")
        
    # Read the body as bytes using Pyodide's Uint8Array
    array_buffer = await obj.arrayBuffer()
    py_bytes = bytes(Uint8Array.new(array_buffer))
    
    content_type = "application/octet-stream"
    if obj.httpMetadata:
        try:
            metadata = obj.httpMetadata.to_py()
            if isinstance(metadata, dict) and "contentType" in metadata:
                content_type = metadata["contentType"]
        except Exception:
            try:
                if hasattr(obj.httpMetadata, "contentType"):
                    content_type = obj.httpMetadata.contentType
            except Exception:
                pass
        
    from fastapi.responses import Response
    return Response(content=py_bytes, media_type=content_type)
