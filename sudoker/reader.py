import cv2
import numpy as np
from typing import Tuple
import pytesseract

class Reader:
    def __init__(self):
        self.orb = cv2.ORB_create(nfeatures=2000)
        self.bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        self.tess_config = '--psm 10 -c tessedit_char_whitelist=123456'
        
    def search_for_grid(self, screen:np.ndarray, grid_size:int=450) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Searches for board and cells coordinates on screenshot
        Args:
        - screen:np.ndarray - cv2 image with screenshot
        - grid_size:int=450 - the size of the output grayscale crop of the board
        Returns:
        - cells:np.ndarray - 36x4 array of cells coordinates in pixels
        - warped_gray:np.ndarray - grid_size*grid_size grayscale square image of a board
        """
        gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                       cv2.THRESH_BINARY_INV, 11, 2)

        # Find the Largest 4-Corner Contour
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        
        sudoku_contour = None
        for c in contours:
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.02 * peri, True)
            if len(approx) == 4:
                sudoku_contour = approx
                break

        if sudoku_contour is None:
            raise ValueError("Could not find a valid 4-corner Sudoku grid.")

        # Sort Corners Consistently
        pts = sudoku_contour.reshape(4, 2)
        sums = pts.sum(axis=1)
        diffs = np.diff(pts, axis=1)
        
        corner_list = [
            pts[np.argmin(sums)], # TL
            pts[np.argmin(diffs)], # TR
            pts[np.argmax(sums)], #BR
            pts[np.argmax(diffs)] #BL
        ]
        
        ordered_corners = np.array(corner_list, dtype="float32")

        # Warp Perspective Target
        destination_list = [
            [0.0, 0.0],
            [float(grid_size - 1), 0.0],
            [float(grid_size - 1), float(grid_size - 1)],
            [0.0, float(grid_size - 1)]
        ]
        
        dst_corners = np.array(destination_list, dtype="float32")
        
        # Execute Warp
        matrix = cv2.getPerspectiveTransform(ordered_corners, dst_corners)
        warped_board = cv2.warpPerspective(screen, matrix, (grid_size, grid_size))
        
        visualized_board = warped_board.copy()
        warped_gray = cv2.cvtColor(warped_board, cv2.COLOR_BGR2GRAY)
        
        matrix_inv = np.linalg.inv(matrix)

        # Slice Grid into 36 Cells
        cells = []
        cell_size = grid_size // 6  
        
        for r in range(6):
            for c in range(6):
                x1 = c * cell_size
                y1 = r * cell_size
                x2 = (c + 1) * cell_size
                y2 = (r + 1) * cell_size
                
                cells.append([x1, y1, x2, y2])
                
        warped_coords = np.array(cells)
        warped_centers = np.column_stack([
            warped_coords[:,2] - (warped_coords[:,2]-warped_coords[:,0])/2,
            warped_coords[:,3] - (warped_coords[:,3]-warped_coords[:,1])/2
        ])
        # Reshape for cv2.perspectiveTransform (requires shape: N x 1 x 2)
        warped_centers = warped_centers.reshape(-1, 1, 2)
        
        # Map Centers back to Absolute Screen Coordinates
        absolute_centers = cv2.perspectiveTransform(warped_centers, matrix_inv)
        absolute_centers = absolute_centers.reshape(6, 6, 2).astype(int)
                
        return warped_coords, absolute_centers, warped_gray
        
    def parse_board(self, cells:np.ndarray, board_img:np.ndarray) -> np.ndarray:
        """
        Uses Tesseract OCR to read the numbers in cells.
        Args:
        - cells:np.ndarray - 36x4 array of cells coordinates in pixels
        - board_img:np.ndarray - grid_size*grid_size grayscale square image of a board
        Returns:
        - board:np.ndarray - 6x6 array of ints whith numbers in cells or 0 if cell is empty.
        """
        assert cells.shape == (36, 4)
        
        board = np.zeros((6, 6), dtype=int)
        
        cell_idx = 0
        
        for r in range(6):
            for c in range(6):
                x1, y1, x2, y2 = cells[cell_idx]
                cell_img = board_img[y1:y2, x1:x2]
                cell_idx += 1
                
                # Cell Cleaning: Crop internal margin (10%) to discard heavy black grid borders
                h, w = cell_img.shape
                margin_h, margin_w = int(h * 0.1), int(w * 0.1)
                cleaned_cell = cell_img[margin_h:h-margin_h, margin_w:w-margin_w]
                
                # Binarize cell for contrast optimization (White digit, Black background)
                _, thresh_cell = cv2.threshold(cleaned_cell, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
                
                # Check for Empty Cells
                white_pixels = np.sum(thresh_cell == 255)
                    
                # Prepare cell for OCR
                ocr_input = cv2.bitwise_not(thresh_cell)
                
                # Recognize the digit
                try:
                    digit_str = pytesseract.image_to_string(ocr_input, config=self.tess_config).strip()
                    if digit_str:
                        board[r][c] = int(digit_str)
                except Exception as e:
                    print(e)
                    
        return board
