# Brightside Goals

Brightside Goals is a small, beginner-friendly Flask app for organizing everyday tasks and celebrating progress. Add tasks with an Easy, Medium, or Hard difficulty to earn points when you complete them. Spend those points on starter or custom rewards, and review your redemption history. The home page shows your current point balance and progress toward a daily points goal.

## Requirements

- Python 3
- Packages listed in `requirements.txt` (Flask and gunicorn)

## Run locally

1. Open a terminal in the project folder.
2. (Optional) Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   python app.py
   ```

5. Open <http://127.0.0.1:5000> in your browser.

## Points

| Difficulty | Points |
| --- | ---: |
| Easy | 10 |
| Medium | 25 |
| Hard | 50 |

The daily progress bar tracks points earned from tasks completed today toward a 100-point goal.

## Data storage

This app stores tasks, rewards, and redemption history in Python lists while it is running. The data is not saved to a database or file, so it resets when the app restarts.
