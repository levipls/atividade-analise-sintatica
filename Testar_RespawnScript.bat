@echo off
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
set "RSP_PYTHON="
set "RSP_FLAGS="
for /d %%D in ("%ProgramFiles%\WindowsApps\OpenAI.CodexPrimaryRuntime.*") do if exist "%%D\dependencies\python\python.exe" set "RSP_PYTHON=%%D\dependencies\python\python.exe"
if defined RSP_PYTHON goto menu
where py >nul 2>nul
if not errorlevel 1 (
    set "RSP_PYTHON=py"
    set "RSP_FLAGS=-3"
    goto menu
)
set "RSP_PYTHON=python"

:menu
cls
echo ===========================================================
echo       RESPAWNSCRIPT - LABORATORIO DO JOGADOR
echo ===========================================================
echo.
echo [1] Editar meu codigo no Bloco de Notas
echo [2] Analisar meu codigo salvo
echo [3] Ver exemplo de combate
echo [4] Ver exemplo com erros
echo [5] Rodar os testes automatizados
echo [0] Sair
echo.
echo Arquivo de teste: examples\laboratorio.rsp
echo Salve com Ctrl+S no editor antes de usar a opcao 2.
echo Este programa analisa o codigo e exibe sua estrutura.
echo.
choice /c 123450 /n /m "Escolha uma opcao: "
if errorlevel 6 goto fim
if errorlevel 5 goto testes
if errorlevel 4 goto erros
if errorlevel 3 goto combate
if errorlevel 2 goto analisar
if errorlevel 1 goto editar
goto fim

:editar
start "" notepad.exe "%~dp0examples\laboratorio.rsp"
goto menu

:analisar
cls
"%RSP_PYTHON%" %RSP_FLAGS% -X utf8 main.py examples\laboratorio.rsp
goto resultado

:combate
cls
"%RSP_PYTHON%" %RSP_FLAGS% -X utf8 main.py examples\combate.rsp
goto resultado

:erros
cls
"%RSP_PYTHON%" %RSP_FLAGS% -X utf8 main.py examples\erros_semanticos.rsp
goto resultado

:testes
cls
"%RSP_PYTHON%" %RSP_FLAGS% -X utf8 -m unittest -v
goto resultado

:resultado
echo.
echo Pressione uma tecla para voltar ao menu.
pause >nul
goto menu

:fim
endlocal
