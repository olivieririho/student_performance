@echo off
echo Fixing SQLAlchemy for Python 3.14 compatibility...
echo.

REM Uninstall old versions
pip uninstall -y sqlalchemy greenlet

REM Install latest compatible versions
pip install sqlalchemy==2.0.31
pip install greenlet==3.0.3

echo.
echo Dependencies updated!
echo Now start the backend server: cd backend && python app.py
echo.
pause
