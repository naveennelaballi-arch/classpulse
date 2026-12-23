"""Vercel entrypoint: same-origin API and built React application."""
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from backend.app.main import app
dist=Path(__file__).resolve().parent/'frontend'/'dist'
if dist.exists():
 app.mount('/assets',StaticFiles(directory=dist/'assets'),name='assets')
 @app.get('/{path:path}',include_in_schema=False)
 def frontend(path:str):
  if path.startswith('api/'):return JSONResponse({'detail':'Not found'},status_code=404)
  return FileResponse(dist/'index.html')
from fastapi.responses import JSONResponse
