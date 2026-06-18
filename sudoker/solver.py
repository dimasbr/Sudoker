import numpy as np
from typing import Optional, Tuple, List

class SudokuSolver:
    def __init__(self):
        pass

    def __is_valid(self, board: np.ndarray, row: int, col: int, num: int) -> bool:
        """
        Checks if placing 'num' at board[row][col] is valid according to 6x6 rules.
        Returns:
        - result: bool
        """
        # Check the row
        if num in board[row, :]:
            return False

        # Check the column
        if num in board[:, col]:
            return False

        # Check the 2x3 sub-grid box
        box_row_start = (row // 2) * 2
        box_col_start = (col // 3) * 3
        
        box = board[box_row_start : box_row_start + 2, box_col_start : box_col_start + 3]
        if (box == num).any():
            return False

        return True

    def __find_empty(self, board: np.ndarray) -> List:
        """
        Finds empty cells (represented by 0) on the board.
        Returns: 
        - cells: List of empty cells
        """
        empty_cells = []
        for r in range(6):
            for c in range(6):
                if board[r][c] == 0: 
                    empty_cells.append((r, c))
        return empty_cells

    def solve(self, board: np.ndarray) -> Optional[np.ndarray]:
        """
        Solves the 6x6 Sudoku board using backtracking. 
        Args:
        - board: np.ndarray - input task
        - inplace: bool - to solve inplace or copy board
        Returns: 
        - solved sudoku: np.ndarray or None if not solvable.
        """
        result = board.copy()
            
        # Find all empty positions that need solving
        empty_cells = self.__find_empty(result)
        if not empty_cells:
            return result
            
        num_empty = len(empty_cells)
        cell_ptr = 0
        
        while cell_ptr < num_empty:
            row, col = empty_cells[cell_ptr]
            current_val = result[row][col]
            
            # Try to find the next valid number starting from current value + 1
            found_valid_num = False
            for next_num in range(current_val + 1, 7):
                if self.__is_valid(result, row, col, next_num):
                    result[row][col] = next_num
                    found_valid_num = True
                    break
            
            if found_valid_num:
                cell_ptr += 1
            else:
                # Move pointer backward to the previous empty cell to increment it
                cell_ptr -= 1
                
                result[row][col] = 0
                
                # If pointer drops below 0, it means the entire puzzle is unsolvable
                if cell_ptr < 0:
                    return None
                    
        return result # Loop finished successfully, board is solved
