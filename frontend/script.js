const fileInput = document.getElementById("file");
const preview = document.querySelector(".preview");
const previewImg = document.getElementById("previewImg");
const result = document.getElementById("result");

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  if (!file) return;
  preview.style.display = "block";
  previewImg.src = URL.createObjectURL(file);
});

function solve() {
  const file = fileInput.files[0];
  if (!file) {
    alert("Upload an image first.");
    return;
  }

  const form = new FormData();
  form.append("image", file);

  fetch("/solve", {
    method: "POST",
    body: form
  })
  .then(res => res.json())
  .then(data => renderGrid(data.solution))
  .catch(() => alert("Failed to solve Sudoku"));
}

function renderGrid(board) {
  result.innerHTML = "";
  const grid = document.createElement("div");
  grid.className = "grid";

  board.flat().forEach(num => {
    const cell = document.createElement("div");
    cell.className = "cell solved";
    cell.textContent = num;
    grid.appendChild(cell);
  });

  result.appendChild(grid);
}