from fastapi import FastAPI

app = FastAPI(title="Mini Point-Cloud Viewer")


@app.get("/health")
def health():
    return {"status": "ok"}
