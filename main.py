from fastapi import FastAPI, HTTPException, UploadFile

from cloud_stats import parse_points, summarize_points
from database import save_cloud

app = FastAPI(title="Mini Point-Cloud Viewer")
MAX_FILE_SIZE = 10 * 1024 * 1024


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
