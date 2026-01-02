import cv2
import numpy as np
import easyocr

# ===================== CONFIG =====================
IMAGE_PATH = "Screenshot from 2025-12-31 11-48-15.png"

GRID_SIZE = 450
CELL_SIZE = 50
INNER_MARGIN = 8
DISPLAY_SIZE = 120

# ===================== LOAD IMAGE =====================
img = cv2.imread(IMAGE_PATH)
if img is None:
    raise FileNotFoundError("Image not found")

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# ===================== GRID DETECTION =====================
blur = cv2.GaussianBlur(gray, (5, 5), 0)

thresh = cv2.adaptiveThreshold(
    blur, 255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY_INV,
    11, 2
)

contours, _ = cv2.findContours(
    thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
)

largest, max_area = None, 0
for cnt in contours:
    area = cv2.contourArea(cnt)
    peri = cv2.arcLength(cnt, True)
    approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)
    if len(approx) == 4 and area > max_area:
        largest, max_area = cnt, area

if largest is None:
    raise Exception("Sudoku grid not found")

x, y, w, h = cv2.boundingRect(largest)
grid = cv2.resize(gray[y:y+h, x:x+w], (GRID_SIZE, GRID_SIZE))

# ===================== LOAD EASYOCR =====================
reader = easyocr.Reader(['en'], gpu=False)

# ===================== BUILD SUDOKU GRID =====================
sudoku = np.zeros((9, 9), dtype=int)

stop = False

for i in range(9):
    if stop:
        break
    for j in range(9):

        # Crop smaller inner cell
        cell = grid[
            i * CELL_SIZE + INNER_MARGIN : (i + 1) * CELL_SIZE - INNER_MARGIN,
            j * CELL_SIZE + INNER_MARGIN : (j + 1) * CELL_SIZE - INNER_MARGIN
        ]

        # Threshold for OCR
        _, cell_bin = cv2.threshold(
            cell, 135, 255, cv2.THRESH_BINARY_INV
        )
        
        # ================= EASYOCR =================
        result = reader.readtext(
            cell_bin,
            detail=0,
            allowlist="123456789l"
        )
        if(result=='l'):
            result[0]=1
        if len(result) > 0 and result[0].isdigit():
            sudoku[i][j] = int(result[0])
        else:
            sudoku[i][j] = 0

        print(f"Cell ({i},{j}) → EasyOCR:", result)

# ===================== OUTPUT =====================
cv2.destroyAllWindows()

def solveSudoku(board: np.ndarray):
    """
    Solves Sudoku in-place.
    board: 9x9 numpy array, empty cells are 0
    """

    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9

    # ------------------------------------------------
    # Initialize bitmasks
    # ------------------------------------------------
    for r in range(9):
        for c in range(9):
            val = board[r, c]
            if val != 0:
                mask = 1 << (val - 1)
                rows[r] |= mask
                cols[c] |= mask
                boxes[(r // 3) * 3 + c // 3] |= mask

    def get_candidates(r, c):
        used = rows[r] | cols[c] | boxes[(r // 3) * 3 + c // 3]
        candidates = []

        for val in range(1, 10):
            mask = 1 << (val - 1)
            if not (used & mask):
                candidates.append(val)

        return candidates

    def backtrack():
        min_candidates = 10
        min_r, min_c = -1, -1

        # ------------------------------------------------
        # MRV heuristic: choose cell with fewest candidates
        # ------------------------------------------------
        for r in range(9):
            for c in range(9):
                if board[r, c] == 0:
                    candidates = get_candidates(r, c)
                    if len(candidates) < min_candidates:
                        min_candidates = len(candidates)
                        min_r, min_c = r, c
                        if min_candidates == 1:
                            return try_values(min_r, min_c)

        if min_candidates == 10:
            return True  # Solved

        return try_values(min_r, min_c)

    def try_values(r, c):
        box_idx = (r // 3) * 3 + c // 3

        for val in get_candidates(r, c):
            mask = 1 << (val - 1)

            # Place value
            board[r, c] = val
            rows[r] |= mask
            cols[c] |= mask
            boxes[box_idx] |= mask

            if backtrack():
                return True

            # Backtrack
            board[r, c] = 0
            rows[r] ^= mask
            cols[c] ^= mask
            boxes[box_idx] ^= mask

        return False

    backtrack()

solveSudoku(sudoku)

print("\nDetected Sudoku Grid using EasyOCR:\n")
print(sudoku)
def pretty_print(board):
    for i in range(9):
        if i % 3 == 0 and i != 0:
            print("-" * 21)
        for j in range(9):
            if j % 3 == 0 and j != 0:
                print("|", end=" ")
            print(board[i, j], end=" ")
        print()

pretty_print(sudoku)

