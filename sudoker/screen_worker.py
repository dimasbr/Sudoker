import pyautogui
import cv2
import numpy as np

class ScreenWorker:
    def __init__(self):
        pass
        
    def make_a_screenshot(self) -> np.ndarray:
        pil_img = pyautogui.screenshot()
        cv2_image = np.array(pil_img)
        cv2_image = cv2.cvtColor(cv2_image, cv2.COLOR_RGB2BGR)
        
        return cv2_image
        
    def enter_sudoku(self, coords:np.ndarray, numbers:np.ndarray) -> None:
        assert len(coords) == len(numbers)
        
        pyautogui.PAUSE = 0.05
        
        screenWidth, screenHeight = pyautogui.size()
        for (x,y),num in zip(coords, numbers):
            pyautogui.click(x, y)
            pyautogui.press(str(num))
