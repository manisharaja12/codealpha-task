@echo off
echo Starting Network Sniffer Dashboard...
echo.
echo Installing requirements...
pip install -r requirements.txt
echo.
echo Starting Flask server...
echo Open your browser and go to: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python app.py
pause