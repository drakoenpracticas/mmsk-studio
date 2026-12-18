@echo off
setlocal
pushd "%~dp0" || exit /b 1

if not exist "app.py" goto missing_app
where py.exe >nul 2>nul
if errorlevel 1 goto missing_python
py -3 -c "import tkinter" >nul 2>nul
if errorlevel 1 goto missing_tk

if /i "%~1"=="--check" goto checked
py -3 "%CD%\app.py"
set "result=%ERRORLEVEL%"
if not "%result%"=="0" echo No se pudo abrir MM-SK Studio. Codigo: %result%
goto finish

:missing_app
echo Falta app.py. Extrae todo el ZIP antes de abrir MM-SK Studio.
set "result=1"
goto finish

:missing_python
echo No se encontro el lanzador py. Instala Python 3 con su lanzador para Windows.
set "result=1"
goto finish

:missing_tk
echo Python 3 no encuentra Tk. Comprueba que Tcl/Tk este instalado.
set "result=1"
goto finish

:checked
echo MM-SK Studio: Python 3, Tk y app.py disponibles.
set "result=0"

:finish
popd
if not "%result%"=="0" if /i not "%~1"=="--check" pause
exit /b %result%
