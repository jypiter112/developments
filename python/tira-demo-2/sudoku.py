#!/usr/bin/env python3
"""
Sudoku – graafinen peli Pythonilla (Tkinter).

Käynnistys:  python sudoku.py

Ohjaus
------
  Hiiri / nuolinäppäimet   Valitse ruutu
  1-9                      Aseta numero (sama numero uudelleen tyhjentää)
  Backspace / Delete / 0   Tyhjennä ruutu
  N                        Muistiinpanotila päälle/pois
  H                        Vihje
  Ctrl+Z                   Kumoa
"""

import copy
import random
import time
import tkinter as tk
from tkinter import messagebox, ttk

# --------------------------------------------------------------------------
#  Sudokulogiikka
# --------------------------------------------------------------------------

DIFFICULTIES = {
    "Helppo": 40,       # annettujen numeroiden määrä
    "Keskitaso": 32,
    "Vaikea": 26,
}


def candidates(grid, r, c):
    """Palauttaa ruutuun (r, c) kelvolliset numerot."""
    used = set(grid[r])
    used.update(grid[i][c] for i in range(9))
    br, bc = r // 3 * 3, c // 3 * 3
    for i in range(3):
        for j in range(3):
            used.add(grid[br + i][bc + j])
    return [n for n in range(1, 10) if n not in used]


def _most_constrained(grid):
    """Etsii tyhjän ruudun, jolla on vähiten vaihtoehtoja."""
    best, best_cand = None, None
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                cand = candidates(grid, r, c)
                if best is None or len(cand) < len(best_cand):
                    best, best_cand = (r, c), cand
                    if not cand:
                        return best, cand
    return best, best_cand


def fill_random(grid):
    """Täyttää ruudukon satunnaisella kelvollisella ratkaisulla."""
    pos, cand = _most_constrained(grid)
    if pos is None:
        return True
    r, c = pos
    random.shuffle(cand)
    for n in cand:
        grid[r][c] = n
        if fill_random(grid):
            return True
        grid[r][c] = 0
    return False


def count_solutions(grid, limit=2):
    """Laskee ratkaisujen määrän (pysähtyy rajaan)."""
    pos, cand = _most_constrained(grid)
    if pos is None:
        return 1
    r, c = pos
    total = 0
    for n in cand:
        grid[r][c] = n
        total += count_solutions(grid, limit)
        grid[r][c] = 0
        if total >= limit:
            break
    return total


def generate_puzzle(clues):
    """Luo uuden sudokun, jolla on täsmälleen yksi ratkaisu."""
    solution = [[0] * 9 for _ in range(9)]
    fill_random(solution)

    puzzle = copy.deepcopy(solution)
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)
    remaining = 81
    for r, c in cells:
        if remaining <= clues:
            break
        backup = puzzle[r][c]
        puzzle[r][c] = 0
        if count_solutions(copy.deepcopy(puzzle)) != 1:
            puzzle[r][c] = backup
        else:
            remaining -= 1
    return puzzle, solution

def _is_valid(board, row, col, num)-> bool:
    if num in board[row]:
        return False
    if any(board[r][col] == num for r in range(9)):
        return False
    br, bc = row // 3 * 3, col // 3 * 3
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            if board[r][c] == num:
                return False
    return True

def _find_empty(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                return (row, col)
    return  None

def solve_board(board):
    empty = _find_empty(board)
    if not empty:
        # couldnt find empty cell
        return board
    row, col = empty
    for num in range(1, 10):
        if _is_valid(board, row, col, num):
            board[row][col] = num # do the change
            result = solve_board(board) # !! rekursion
            if result:
                board = result
                return result
            board[row][col] = 0 # backtracking
    return None # no solution

# --------------------------------------------------------------------------
#  Käyttöliittymä
# --------------------------------------------------------------------------

CELL = 62
MARGIN = 12
BOARD = CELL * 9 + MARGIN * 2

COL_BG = "#ffffff"
COL_PEER = "#eef2f7"
COL_SELECTED = "#bcd7f7"
COL_SAME = "#ffe9a8"
COL_WRONG_BG = "#ffd0d0"
COL_GIVEN = "#1c1c1c"
COL_USER = "#1a56c4"
COL_CONFLICT = "#d62828"
COL_NOTE = "#7a7a7a"
COL_LINE_THIN = "#b8bfc9"
COL_LINE_THICK = "#2b2f36"


class SudokuApp:
    def __init__(self, root):
        self.root = root
        root.title("Sudoku")
        root.resizable(False, False)

        self.difficulty = tk.StringVar(value="Keskitaso")
        self.notes_mode = False
        self.timer_job = None
        self.finished = False

        self._build_ui()
        self._bind_keys()
        self.new_game()

    # ---------------------------------------------------------- rakenne
    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.grid(row=0, column=0)

        self.canvas = tk.Canvas(main, width=BOARD, height=BOARD,
                                bg=COL_BG, highlightthickness=0)
        self.canvas.grid(row=0, column=0, rowspan=2, padx=(0, 14))
        self.canvas.bind("<Button-1>", self._on_click)

        side = ttk.Frame(main)
        side.grid(row=0, column=1, sticky="n")

        self.timer_label = ttk.Label(side, text="00:00",
                                     font=("Helvetica", 22, "bold"))
        self.timer_label.pack(pady=(0, 2))
        self.info_label = ttk.Label(side, text="", foreground="#555")
        self.info_label.pack(pady=(0, 12))

        ttk.Label(side, text="Vaikeustaso").pack(anchor="w")
        combo = ttk.Combobox(side, textvariable=self.difficulty,
                             values=list(DIFFICULTIES), state="readonly",
                             width=16)
        combo.pack(pady=(0, 6))
        ttk.Button(side, text="Uusi peli", command=self.new_game,
                   width=18).pack(pady=(0, 14))

        # Numeronäppäimet
        pad = ttk.Frame(side)
        pad.pack(pady=(0, 10))
        self.pad_buttons = {}
        for n in range(1, 10):
            b = tk.Button(pad, text=str(n), width=3, height=1,
                          font=("Helvetica", 16, "bold"),
                          command=lambda n=n: self.enter_number(n))
            b.grid(row=(n - 1) // 3, column=(n - 1) % 3, padx=2, pady=2)
            self.pad_buttons[n] = b

        self.notes_btn = tk.Button(side, text="Muistiinpanot: POIS (N)",
                                   width=22, command=self.toggle_notes)
        self.notes_btn.pack(pady=2)
        for text, cmd in (("Tyhjennä ruutu", self.clear_cell),
                          ("Kumoa (Ctrl+Z)", self.undo),
                          ("Vihje (H)", self.hint),
                          ("Tarkista", self.check),
                          ("Näytä ratkaisu", self.show_solution)):
            tk.Button(side, text=text, width=22, command=cmd).pack(pady=2)
        tk.Button(side, text="Ratkaise", width=22, command=self.solve_clicked).pack(pady=2)

        self.status = ttk.Label(main, text="", foreground="#555",
                                wraplength=220, justify="left")
        self.status.grid(row=1, column=1, sticky="sw")

    def _bind_keys(self):
        r = self.root
        for n in range(1, 10):
            r.bind(str(n), lambda e, n=n: self.enter_number(n))
            r.bind(f"<KP_{n}>", lambda e, n=n: self.enter_number(n))
        for k in ("0", "<BackSpace>", "<Delete>", "<KP_0>"):
            r.bind(k, lambda e: self.clear_cell())
        r.bind("<Up>", lambda e: self.move(-1, 0))
        r.bind("<Down>", lambda e: self.move(1, 0))
        r.bind("<Left>", lambda e: self.move(0, -1))
        r.bind("<Right>", lambda e: self.move(0, 1))
        r.bind("n", lambda e: self.toggle_notes())
        r.bind("N", lambda e: self.toggle_notes())
        r.bind("h", lambda e: self.hint())
        r.bind("H", lambda e: self.hint())
        r.bind("S", lambda e: solve_board(self.puzzle))
        r.bind("<Control-z>", lambda e: self.undo())

    # ---------------------------------------------------------- pelin tila
    def new_game(self):
        self.root.config(cursor="watch")
        self.root.update_idletasks()
        clues = DIFFICULTIES[self.difficulty.get()]
        self.puzzle, self.solution = generate_puzzle(clues)
        self.root.config(cursor="")

        self.values = copy.deepcopy(self.puzzle)
        self.notes = [[set() for _ in range(9)] for _ in range(9)]
        self.given = [[self.puzzle[r][c] != 0 for c in range(9)]
                      for r in range(9)]
        self.selected = None
        self.wrong = set()
        self.undo_stack = []
        self.hints_used = 0
        self.finished = False
        self.notes_mode = False
        self._update_notes_btn()
        self.status.config(text="Valitse ruutu ja kirjoita numero.")

        self.start_time = time.time()
        self._tick()
        self.redraw()

    def _tick(self):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None
        if self.finished:
            return
        s = int(time.time() - self.start_time)
        self.timer_label.config(text=f"{s // 60:02d}:{s % 60:02d}")
        self.timer_job = self.root.after(500, self._tick)

    # ---------------------------------------------------------- toiminnot
    def solve_clicked(self):
        board = copy.deepcopy(self.puzzle)   # kopio, ettei alkuperäinen muutu
        solved = solve_board(board)
        if solved is None:
            messagebox.showinfo("Sudoku", "Ratkaisua ei löytynyt.")
            return
        self.values = solved                 # tallenna ratkaisu pelin tilaan
        self.notes = [[set() for _ in range(9)] for _ in range(9)]
        self.finished = True                 # estä muokkaus ja pysäytä ajastin
        self.redraw()                        # piirrä ruudukko uudelleen

    def _on_click(self, event):
        c = (event.x - MARGIN) // CELL
        r = (event.y - MARGIN) // CELL
        if 0 <= r < 9 and 0 <= c < 9:
            self.selected = (r, c)
            self.redraw()

    def move(self, dr, dc):
        if self.selected is None:
            self.selected = (4, 4)
        else:
            r, c = self.selected
            self.selected = ((r + dr) % 9, (c + dc) % 9)
        self.redraw()

    def _snapshot(self):
        self.undo_stack.append((copy.deepcopy(self.values),
                                copy.deepcopy(self.notes)))
        if len(self.undo_stack) > 200:
            self.undo_stack.pop(0)

    def toggle_notes(self):
        self.notes_mode = not self.notes_mode
        self._update_notes_btn()

    def _update_notes_btn(self):
        if self.notes_mode:
            self.notes_btn.config(text="Muistiinpanot: PÄÄLLÄ (N)",
                                  relief="sunken", bg="#cfe3ff")
        else:
            self.notes_btn.config(text="Muistiinpanot: POIS (N)",
                                  relief="raised", bg=self.root.cget("bg"))

    def enter_number(self, n):
        if self.finished or self.selected is None:
            if not self.finished:
                self.status.config(text="Valitse ensin ruutu.")
            return
        r, c = self.selected
        if self.given[r][c]:
            return
        self.wrong.clear()
        self._snapshot()

        if self.notes_mode:
            if self.values[r][c] == 0:
                if n in self.notes[r][c]:
                    self.notes[r][c].discard(n)
                else:
                    self.notes[r][c].add(n)
        else:
            if self.values[r][c] == n:
                self.values[r][c] = 0
            else:
                self.values[r][c] = n
                self.notes[r][c].clear()
                self._remove_peer_notes(r, c, n)
        self.redraw()
        self._check_win()

    def _remove_peer_notes(self, r, c, n):
        for i in range(9):
            self.notes[r][i].discard(n)
            self.notes[i][c].discard(n)
        br, bc = r // 3 * 3, c // 3 * 3
        for i in range(3):
            for j in range(3):
                self.notes[br + i][bc + j].discard(n)

    def clear_cell(self):
        if self.finished or self.selected is None:
            return
        r, c = self.selected
        if self.given[r][c]:
            return
        if self.values[r][c] == 0 and not self.notes[r][c]:
            return
        self.wrong.clear()
        self._snapshot()
        self.values[r][c] = 0
        self.notes[r][c].clear()
        self.redraw()

    def undo(self):
        if self.finished or not self.undo_stack:
            return
        self.values, self.notes = self.undo_stack.pop()
        self.wrong.clear()
        self.redraw()

    def hint(self):
        if self.finished:
            return
        target = None
        if self.selected:
            r, c = self.selected
            if not self.given[r][c] and self.values[r][c] != self.solution[r][c]:
                target = (r, c)
        if target is None:
            empties = [(r, c) for r in range(9) for c in range(9)
                       if self.values[r][c] != self.solution[r][c]]
            if not empties:
                return
            target = random.choice(empties)
        r, c = target
        self.wrong.clear()
        self._snapshot()
        n = self.solution[r][c]
        self.values[r][c] = n
        self.notes[r][c].clear()
        self._remove_peer_notes(r, c, n)
        self.selected = (r, c)
        self.hints_used += 1
        self.status.config(text=f"Vihjeitä käytetty: {self.hints_used}")
        self.redraw()
        self._check_win()

    def check(self):
        if self.finished:
            return
        self.wrong = {(r, c) for r in range(9) for c in range(9)
                      if self.values[r][c] != 0
                      and self.values[r][c] != self.solution[r][c]}
        if self.wrong:
            self.status.config(text=f"{len(self.wrong)} väärää ruutua "
                                    "merkitty punaisella.")
        else:
            self.status.config(text="Tähän asti kaikki oikein!")
        self.redraw()

    def show_solution(self):
        if self.finished:
            return
        if not messagebox.askyesno("Näytä ratkaisu",
                                   "Haluatko varmasti nähdä ratkaisun?"):
            return
        self.values = copy.deepcopy(self.solution)
        self.notes = [[set() for _ in range(9)] for _ in range(9)]
        self.wrong.clear()
        self.finished = True
        self.status.config(text="Ratkaisu näytetty. Aloita uusi peli!")
        self.redraw()

    def _conflicts(self, r, c):
        """Onko ruudun numero ristiriidassa rivin/sarakkeen/laatikon kanssa."""
        v = self.values[r][c]
        if v == 0:
            return False
        for i in range(9):
            if i != c and self.values[r][i] == v:
                return True
            if i != r and self.values[i][c] == v:
                return True
        br, bc = r // 3 * 3, c // 3 * 3
        for i in range(3):
            for j in range(3):
                rr, cc = br + i, bc + j
                if (rr, cc) != (r, c) and self.values[rr][cc] == v:
                    return True
        return False

    def _check_win(self):
        if self.values == self.solution:
            self.finished = True
            self.selected = None
            self.redraw()
            s = int(time.time() - self.start_time)
            self.status.config(text="Onnittelut, sudoku ratkaistu!")
            msg = (f"Ratkaisit sudokun ajassa {s // 60:02d}:{s % 60:02d}.\n"
                   f"Vihjeitä käytetty: {self.hints_used}\n\n"
                   "Aloitetaanko uusi peli?")
            if messagebox.askyesno("Voitto!", msg):
                self.new_game()

    # ---------------------------------------------------------- piirtäminen
    def redraw(self):
        cv = self.canvas
        cv.delete("all")

        sel = self.selected
        sel_val = self.values[sel[0]][sel[1]] if sel else 0

        # Taustat
        for r in range(9):
            for c in range(9):
                color = COL_BG
                if sel:
                    sr, sc = sel
                    same_box = (r // 3 == sr // 3 and c // 3 == sc // 3)
                    if r == sr or c == sc or same_box:
                        color = COL_PEER
                    if sel_val and self.values[r][c] == sel_val:
                        color = COL_SAME
                    if (r, c) == sel:
                        color = COL_SELECTED
                if (r, c) in self.wrong:
                    color = COL_WRONG_BG
                x, y = MARGIN + c * CELL, MARGIN + r * CELL
                cv.create_rectangle(x, y, x + CELL, y + CELL,
                                    fill=color, outline="")

        # Viivat
        for i in range(10):
            thick = i % 3 == 0
            w = 3 if thick else 1
            col = COL_LINE_THICK if thick else COL_LINE_THIN
            p = MARGIN + i * CELL
            cv.create_line(MARGIN, p, MARGIN + 9 * CELL, p, width=w, fill=col)
            cv.create_line(p, MARGIN, p, MARGIN + 9 * CELL, width=w, fill=col)

        # Numerot ja muistiinpanot
        for r in range(9):
            for c in range(9):
                x, y = MARGIN + c * CELL, MARGIN + r * CELL
                v = self.values[r][c]
                if v:
                    if self.given[r][c]:
                        color, font = COL_GIVEN, ("Helvetica", 28, "bold")
                    else:
                        color, font = COL_USER, ("Helvetica", 28)
                        if self._conflicts(r, c):
                            color = COL_CONFLICT
                    cv.create_text(x + CELL / 2, y + CELL / 2,
                                   text=str(v), fill=color, font=font)
                else:
                    for n in self.notes[r][c]:
                        nx = x + (n - 1) % 3 * (CELL / 3) + CELL / 6
                        ny = y + (n - 1) // 3 * (CELL / 3) + CELL / 6
                        cv.create_text(nx, ny, text=str(n),
                                       fill=COL_NOTE, font=("Helvetica", 11))

        # Valitun ruudun reunus
        if sel:
            x, y = MARGIN + sel[1] * CELL, MARGIN + sel[0] * CELL
            cv.create_rectangle(x + 1, y + 1, x + CELL - 1, y + CELL - 1,
                                outline="#2f6fd6", width=3)

        # Numeronäppäinten tila (poissa käytöstä, kun numero on 9 kertaa)
        for n, b in self.pad_buttons.items():
            count = sum(row.count(n) for row in self.values)
            b.config(state="disabled" if count >= 9 else "normal")

        done = sum(1 for r in range(9) for c in range(9) if self.values[r][c])
        self.info_label.config(
            text=f"{self.difficulty.get()} · täytetty {done}/81")


def main():
    root = tk.Tk()
    SudokuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()