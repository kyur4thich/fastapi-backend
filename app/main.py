from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI(title="Projects API")

class Project(BaseModel):
    id: int | None = None
    name: str
    description: str = ""

def db():
    con = sqlite3.connect("projects.db")
    con.execute("CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, name TEXT, description TEXT)")
    return con

@app.get("/health")
def health(): return {"ok": True}

@app.get("/projects")
def list_projects():
    con = db()
    rows = con.execute("SELECT id, name, description FROM projects").fetchall()
    return [{"id": r[0], "name": r[1], "description": r[2]} for r in rows]

@app.post("/projects", status_code=201)
def create_project(p: Project):
    con = db()
    cur = con.execute("INSERT INTO projects(name, description) VALUES(?, ?)", (p.name, p.description))
    con.commit()
    return {"id": cur.lastrowid, **p.model_dump()}

@app.get("/projects/{pid}")
def get_project(pid: int):
    con = db()
    row = con.execute("SELECT id, name, description FROM projects WHERE id=?", (pid,)).fetchone()
    if not row: raise HTTPException(404, "Not found")
    return {"id": row[0], "name": row[1], "description": row[2]}

@app.delete("/projects/{pid}", status_code=204)
def delete_project(pid: int):
    con = db()
    con.execute("DELETE FROM projects WHERE id=?", (pid,))
    con.commit()
    return {}
