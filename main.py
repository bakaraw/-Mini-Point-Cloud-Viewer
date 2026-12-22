from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from cloud_stats import parse_points, sample_points, summarize_points
from database import init_db, load_cloud, load_clouds, save_cloud

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(title="Mini Point-Cloud Viewer", lifespan=lifespan)
MAX_FILE_SIZE = 10 * 1024 * 1024
POINT_LIMIT = 5_000
STATIC_DIR = Path(__file__).with_name("static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def viewer():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/clouds", status_code=201)
def upload_cloud(file: UploadFile):
    content = file.file.read(MAX_FILE_SIZE + 1)
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File must be 10 MiB or smaller.")

    points, skipped_lines = parse_points(content)
    stats = summarize_points(points, skipped_lines)
    filename = file.filename or "cloud.txt"
    cloud_id = save_cloud(filename, points, stats)
    return {"id": cloud_id, "filename": filename, **stats}

@app.get("/api/clouds")
def list_clouds():
    return load_clouds()


@app.get("/api/clouds/{cloud_id}")
def get_cloud(cloud_id: int):
    cloud = load_cloud(cloud_id)
    if cloud is None:
        raise HTTPException(status_code=404, detail="Cloud not found.")

    points = cloud["points"]
    cloud["downsampled"] = len(points) > POINT_LIMIT
    if cloud["downsampled"]:
        cloud["points"] = sample_points(points, POINT_LIMIT)
    return cloud
