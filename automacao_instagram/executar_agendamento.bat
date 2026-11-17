@echo off
:: ==========================================
:: Agendador do Instagram
:: Lojas Melos
:: ==========================================
title Agendador Instagram

:MENU
cls
echo.
echo ==============================================================
echo        BEM-VINDO AO AGENDADOR DO INSTAGRAM (LOJAS MELOS)
echo ==============================================================
echo.
echo --- MODO INVISIVEL (Deixa o PC livre para voce usar) ---
echo 1. Fazer o Login Inicial (Rodar apenas a 1a vez)
echo 2. Executar AGENDAMENTO INVISIVEL
echo.
echo --- MODO CLASSICO (Usa o seu mouse e tela) ---
echo 3. Executar AGENDAMENTO REAL (Mouse e Teclado)
echo 4. Simular Agendamento (Apenas mostrar o que vai acontecer)
echo.
echo 5. Sair
echo.

set /p opcao="Escolha uma opcao (1 a 5): "

if "%opcao%"=="1" (
    echo.
    python login_instagram.py
    pause
    goto MENU
)

if "%opcao%"=="2" (
    echo.
    echo Iniciando o modo INVISIVEL... Pode continuar usando o computador!
    python agendar_instagram_invisivel.py
    pause
    goto MENU
)

if "%opcao%"=="3" (
    echo.
    echo Iniciando o modo REAL CLASSICO. Nao mexa no mouse!
    python agendar_instagram.py
    pause
    goto MENU
)

if "%opcao%"=="4" (
    echo.
    echo Iniciando o modo SIMULACAO...
    python agendar_instagram.py --dry-run
    pause
    goto MENU
)

if "%opcao%"=="5" (
    exit
)

echo Opcao invalida.
pause
goto MENU
