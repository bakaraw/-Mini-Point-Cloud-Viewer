# Mini Point-Cloud Viewer

I'm keeping this small: a FastAPI backend for reading point files and a viewer for looking at them from above. Right now the health check works, and the parsing and stats code is ready. The upload route and viewer aren't hooked up in this repo yet.

## Run it

From the project folder in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open [the API docs](http://127.0.0.1:8000/docs) or check [`/health`](http://127.0.0.1:8000/health) to make sure the server started.

## How the parser works

Each line should have three numbers in `x,y,z` order. The parser keeps the valid points and counts the lines it skips. Blank lines, invalid numbers, and values like `NaN` or infinity don't count as points.

The stats code takes the smallest and largest value on each axis for the bounding box. The centroid is the average X, Y, and Z. If there are no valid points, both are `None`.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

## AI use

I used ChatGPT to scaffold FastAPI and help write and test the parser and stats code.
