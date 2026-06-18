from sudoker import ScreenWorker, Reader, SudokuSolver
import numpy as np
import time
import cv2
import argparse

def main(pause):
    time.sleep(pause)
    sw = ScreenWorker()
    screen = sw.make_a_screenshot()
    
    reader = Reader()        
    cells, unwarped_centers, warped = reader.search_for_grid(screen)
    
    for c in unwarped_centers.reshape(-1, 2):
        cv2.rectangle(screen, (c[0]-2, c[1]-2), (c[0]+2, c[1]+2), color=(0, 0, 255))
    
    board = reader.parse_board(cells, warped)
    
    solver = SudokuSolver()
    res = solver.solve(board)
    
    if res is None:
        raise Exception('Readen sudoku is unsolvable!')
    
    empty_mask = (board == 0)
    
    missing_cell_centers = unwarped_centers[empty_mask]
    missing_cell_values = res[empty_mask]
    
    sw.enter_sudoku(missing_cell_centers, missing_cell_values)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
                    prog='Sudoker',
                    description='The application for solving mini-sudoku by reading a board from the screen and emulating mouse and keyboard keys',
                    epilog='Made for fun and lulz')
                    
    parser.add_argument('-p', '--pause', type=int, help='''Time in seconds before launching the application and reading a screen.
    Can be used to minimize terminal window and maximize sudoku.''', default=2)
    
    args = parser.parse_args()
    
    main(args.pause)

