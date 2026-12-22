const form = document.getElementById("upload-form");
const uploadButton = document.getElementById("upload-button");
const status = document.getElementById("status");
const files = document.getElementById("files");
const emptyList = document.getElementById("empty-list");
const detail = document.getElementById("detail");
const filename = document.getElementById("filename");
const counts = document.getElementById("counts");
const stats = document.getElementById("stats");
const axes = document.getElementById("axes");
const plotNote = document.getElementById("plot-note");
const legend = document.getElementById("legend");
const canvas = document.getElementById("plot");
const context = canvas.getContext("2d");
let detailRequest = 0;

async function request(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(typeof error.detail === "string" ? error.detail : "Request failed.");
  }
  return response.json();
}

async function loadFiles() {
  const clouds = await request("/api/clouds");
  files.replaceChildren();
  emptyList.hidden = clouds.length > 0;

  for (const cloud of clouds) {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.textContent = cloud.filename + " (" + cloud.valid_points.toLocaleString() + " points)";
    button.addEventListener("click", () => showCloud(cloud.id));
    item.append(button);
    files.append(item);
  }
}

async function showCloud(id) {
  const currentRequest = ++detailRequest;
  detail.hidden = true;
  status.textContent = "Loading file…";
  try {
    const cloud = await request("/api/clouds/" + id);
    if (currentRequest !== detailRequest) return;
    filename.textContent = cloud.filename;
    counts.textContent = cloud.valid_points.toLocaleString() + " valid · " +
      cloud.skipped_lines.toLocaleString() + " skipped";
    showStats(cloud);
    drawPlot(cloud);
    detail.hidden = false;
    status.textContent = "";
  } catch (error) {
    if (currentRequest === detailRequest) status.textContent = error.message;
  }
}

function showStats(cloud) {
  axes.replaceChildren();
  stats.hidden = !cloud.bounding_box;
  if (!cloud.bounding_box) return;

  for (const axis of ["x", "y", "z"]) {
    const bounds = cloud.bounding_box[axis];
    const row = axes.insertRow();
    for (const value of [axis.toUpperCase(), bounds.min, bounds.max, cloud.centroid[axis]]) {
      row.insertCell().textContent = value.toLocaleString(undefined, {maximumSignificantDigits: 8});
    }
  }
}

function drawPlot(cloud) {
  context.clearRect(0, 0, canvas.width, canvas.height);
  const hasPoints = cloud.points.length > 0;
  canvas.hidden = !hasPoints;
  legend.hidden = !hasPoints;

  if (!hasPoints) {
    plotNote.textContent = "This file has no valid points to draw.";
    return;
  }

  plotNote.textContent = cloud.downsampled
    ? "Showing " + cloud.points.length.toLocaleString() + " of " +
      cloud.valid_points.toLocaleString() + " points. Stats are for the full file."
    : "";

  const bounds = cloud.bounding_box;
  const padding = 16;
  // Normalize first so the spans stay finite even for very large coordinates.
  const xyUnit = Math.max(1, Math.abs(bounds.x.min), Math.abs(bounds.x.max),
    Math.abs(bounds.y.min), Math.abs(bounds.y.max));
  const minX = bounds.x.min / xyUnit;
  const minY = bounds.y.min / xyUnit;
  const spanX = bounds.x.max / xyUnit - minX;
  const spanY = bounds.y.max / xyUnit - minY;
  const scaleX = spanX ? (canvas.width - 2 * padding) / spanX : Infinity;
  const scaleY = spanY ? (canvas.height - 2 * padding) / spanY : Infinity;
  const scale = Math.min(scaleX, scaleY);
  const zUnit = Math.max(1, Math.abs(bounds.z.min), Math.abs(bounds.z.max));
  const minZ = bounds.z.min / zUnit;
  const spanZ = bounds.z.max / zUnit - minZ;

  for (const [x, y, z] of cloud.points) {
    const px = Number.isFinite(scale)
      ? canvas.width / 2 + (x / xyUnit - minX - spanX / 2) * scale
      : canvas.width / 2;
    // Canvas Y increases down the screen, so the plot flips it.
    const py = Number.isFinite(scale)
      ? canvas.height / 2 - (y / xyUnit - minY - spanY / 2) * scale
      : canvas.height / 2;
    const height = spanZ ? (z / zUnit - minZ) / spanZ : 0.5;
    context.fillStyle = "hsl(" + (220 * (1 - height)) + " 75% 40%)";
    context.fillRect(px - 1, py - 1, 3, 3);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  uploadButton.disabled = true;
  status.textContent = "Uploading…";
  try {
    const cloud = await request("/api/clouds", {method: "POST", body: new FormData(form)});
    form.reset();
    await loadFiles();
    await showCloud(cloud.id);
  } catch (error) {
    status.textContent = error.message;
  } finally {
    uploadButton.disabled = false;
  }
});

loadFiles().catch((error) => { status.textContent = error.message; });
