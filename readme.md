# Sudoker
Sudoker is a Python application that automatically solves mini-Sudoku puzzles directly from your screen. 
It uses computer vision (CV) to detect the board, Tesseract OCR to read existing digits, 
and keyboard/mouse emulation to fill in the missing numbers.

## Features

*   **Screen Recognition**: Finds the Sudoku board on your screen automatically using simple CV methods.
*   **OCR Processing**: Reads pre-filled numbers using Tesseract.
*   **Auto-Solving**: Computes the correct solution for the mini-Sudoku puzzle.
*   **Input Emulation**: Simulates mouse clicks and keystrokes to type in the answers.

## Requirements

### System Dependencies
You need to install the Tesseract OCR engine on your system 
and gnome-screenshot for pyautogui.

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install tesseract-ocr gnome-screenshot
```

### Python Packages
Install the required Python library dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application using the following command:
```bash
python3 -m sudoker.main
```

### CLI Arguments
*   `-p <seconds>`: Sets a delay timer before execution. Use this to minimize your terminal and bring the Sudoku game window into focus.
