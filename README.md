# Mini Point-Cloud Viewer

I'm keeping this small: a FastAPI backend for reading point files and a viewer for looking at them from above. Right now you can upload files, list them, and fetch the points and stats for one file. The viewer isn't hooked up in this repo yet.

## Run it

From the project folder in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open [the API docs](http://127.0.0.1:8000/docs) or check [`/health`](http://127.0.0.1:8000/health) to make sure the server started.

## Try an upload

In `/docs`, open `POST /api/clouds`, click **Try it out**, and pick a text file. The response gives you the saved file's ID and stats. SQLite saves the stats and points in `clouds.sqlite3` so the viewer can use them later. Uploads are capped at 10 MiB because the parser reads the file into memory.

## Browse uploads

- `GET /api/clouds` lists uploads and their stats, newest first. It doesn't include the points.
- `GET /api/clouds/{cloud_id}` returns the stats and points for one upload. If there are more than 5,000 points, it returns 5,000 spaced through the file in order and sets `downsampled` to `true`. The counts, bounds, and centroid still describe the full file.

The detail route reads the full point list from SQLite before sampling. That's simple for these files, but I'd change how the points are stored if I needed to handle much bigger uploads.

## How the parser works

Each line should have three numbers in `x,y,z` order. The parser keeps the valid points and counts the lines it skips. Blank lines, invalid numbers, and values like `NaN` or infinity don't count as points.

The stats code takes the smallest and largest value on each axis for the bounding box. The centroid is the average X, Y, and Z. If there are no valid points, both are `None`.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

## AI use

I used ChatGPT to scaffold FastAPI, help write and test the parser and stats code, connect the upload route to SQLite, and implement and test the list, detail, and sampling logic.
