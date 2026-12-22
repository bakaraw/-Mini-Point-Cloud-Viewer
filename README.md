# Mini Point-Cloud Viewer

This is a small app for uploading point files and looking at them from above. FastAPI handles the upload and SQLite keeps the points and stats. The page is plain HTML, CSS, and JavaScript, so there's no separate frontend build.

## Run it

From the project folder in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open [the viewer](http://127.0.0.1:8000/) to upload a file or pick one from the list. The canvas plots X and Y, with Z shown by color. For the API on its own, open [the API docs](http://127.0.0.1:8000/docs) or check [`/health`](http://127.0.0.1:8000/health) to make sure the server started.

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

## With more time

I'd read uploads line by line and avoid loading every point into memory just to draw a sample. I'd also add zoom and pan for dense clouds.

## AI use

I used ChatGPT to scaffold FastAPI, help write and test the parser and stats code, connect the upload route to SQLite, and help implement and test the list, detail, sampling, and canvas viewer.
