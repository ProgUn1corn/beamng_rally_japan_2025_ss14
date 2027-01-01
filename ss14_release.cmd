@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0work\ss14" || exit /b 1
if exist "..\py_env\Scripts\python.exe" (
    "..\py_env\Scripts\python.exe" -B release_ss14.py
) else (
    python -B release_ss14.py
)
set "result=%errorlevel%"
popd
if not "%result%"=="0" pause
exit /b %result%
