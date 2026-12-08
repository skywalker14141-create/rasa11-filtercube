@echo off
setlocal
set "FREECAD_EXE=D:\FreeCAD_26.3\bin\freecad.exe"
if not exist "%FREECAD_EXE%" (
  echo FreeCAD est introuvable a cet emplacement : %FREECAD_EXE%
  pause
  exit /b 1
)
start "" "%FREECAD_EXE%" "%~dp0RASA11-V7-Assemble.FCStd" "%~dp0Choisir-un-filtre.FCMacro"
