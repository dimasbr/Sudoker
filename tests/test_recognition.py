from sudoker import ScreenWorker, Reader, SudokuSolver
import numpy as np
import cv2

class TestRecognition:
    def test_screenshot(self):
        sw = ScreenWorker()
        screen = sw.make_a_screenshot()
        
        assert screen.shape[0] > 100 and screen.shape[1] > 100 and screen.shape[2] == 3 # Screenshot probably would be bigger then 100px and there are 3 channels
        assert (screen != 0).any() # And contain some non-zeroes

    def test_grid_search(self):
        reader = Reader()
        
        screenshot = cv2.imread('tests/images/screenshots/1.png')
        
        reader.search_for_grid(screenshot)
        
    def test_OCR_works(self):
        reader = Reader()
        
        screenshot = cv2.imread('tests/images/screenshots/1.png')
        
        cells, _, warped = reader.search_for_grid(screenshot)
        board = reader.parse_board(cells, warped)
        assert np.array_equal(board, np.array([
                [0, 3, 0, 6, 0, 0],
                [1, 0, 0, 0, 2, 0],
                [0, 0, 2, 0, 0, 0],
                [0, 0, 0, 3, 0, 0],
                [0, 6, 0, 0, 0, 5],
                [0, 0, 3, 0, 1, 0]
            ])
        )
    
class TestSolving:
    def test_solving_1(self):
        board = np.array([
                [0, 3, 0, 6, 0, 0],
                [1, 0, 0, 0, 2, 0],
                [0, 0, 2, 0, 0, 0],
                [0, 0, 0, 3, 0, 0],
                [0, 6, 0, 0, 0, 5],
                [0, 0, 3, 0, 1, 0]
            ])
            
        solver = SudokuSolver()
        res = solver.solve(board)
        
        assert not res is None
        assert np.array_equal(res, np.array([
                [2, 3, 5, 6, 4, 1],
                [1, 4, 6, 5, 2, 3],
                [3, 5, 2, 1, 6, 4],
                [6, 1, 4, 3, 5, 2],
                [4, 6, 1, 2, 3, 5],
                [5, 2, 3, 4, 1, 6]
            ])
        )
