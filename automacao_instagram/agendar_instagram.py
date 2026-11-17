import os
import sys
import time
import json
import shutil
import logging
import argparse
import subprocess
import ctypes
from datetime import datetime, timedelta
from pathlib import Path
import pyautogui
import pyperclip

# =============================================================================
# Automação de Agendamento 100% Autônoma no App do Instagram - Lojas Melos
# =============================================================================
# COM RECONHECIMENTO DE IMAGEM PARA PRECISÃO TOTAL
# =============================================================================

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

user32 = ctypes.windll.user32
try:
    hwinsta = user32.OpenWindowStationW("WinSta0", False, 0x02000000)
    if hwinsta:
        user32.SetProcessWindowStation(hwinsta)
    hdesk = user32.OpenDesktopW("default", 0, False, 0x02000000)
    if hdesk:
        user32.SetThreadDesktop(hdesk)
except Exception:
    pass

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.5

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("agendamento.log", mode="a", encoding="utf-8")
    ]
)
logger = logging.getLogger("AgendadorInstagramLojasMelos")

APP_ID_WINDOWS = "Facebook.InstagramBeta_8xx8rvfyw5nnt!App"

# Coordenadas fixas (menu lateral nunca muda de lugar quando maximizado)
COORD_CRIAR = (42, 594)
COORD_POSTAR = (62, 659)
COORD_SELECIONAR = (962, 627)

# Coordenadas que serão descobertas dinamicamente
COORD_AVANCAR = None


def carregar_configuracao(caminho_config: Path):
    padrao = {
        "pasta_origem": "../a postar",
        "pasta_destino": "../postado",
        "data_inicio": "amanha",
        "horarios": ["18:00"],
        "intervalo_dias": 1,
        "mover_apos_agendar": True,
        "tempo_espera_pos_programar": 10
    }
    if caminho_config.exists():
        try:
            with open(caminho_config, "r", encoding="utf-8") as f:
                padrao.update(json.load(f))
        except Exception:
            pass
    return padrao


def obter_pastas_a_postar(pasta_raiz: Path):
    if not pasta_raiz.exists():
        return []

    itens = []
    for item in sorted(pasta_raiz.iterdir()):
        if not item.is_dir():
            continue

        img = None
        for arquivo in item.iterdir():
            if arquivo.is_file() and arquivo.suffix.lower() in [".jpg", ".jpeg", ".png"]:
                img = arquivo
                break

        leg_path = None
        for arquivo in item.iterdir():
            if arquivo.is_file() and arquivo.suffix.lower() == ".txt":
                leg_path = arquivo
                break

        leg_texto = ""
        if leg_path and leg_path.exists():
            with open(leg_path, "r", encoding="utf-8-sig") as f:
                leg_texto = f.read().strip()

        if img and leg_texto:
            itens.append({
                "pasta": item,
                "nome": item.name,
                "imagem": img,
                "legenda": leg_texto,
                "tamanho_legenda": len(leg_texto)
            })

    return itens


def gerar_calendario(itens, data_inicio_str="amanha", horarios=None, intervalo_dias=1):
    if not horarios:
        horarios = ["18:00"]

    if data_inicio_str.lower() in ["amanha", "amanhã", "tomorrow"]:
        base_date = datetime.now() + timedelta(days=1)
    elif data_inicio_str.lower() in ["hoje", "today"]:
        base_date = datetime.now()
    elif data_inicio_str.lower() in ["1_semana", "uma_semana", "1 semana"]:
        base_date = datetime.now() + timedelta(days=7)
    else:
        try:
            base_date = datetime.strptime(data_inicio_str, "%Y-%m-%d")
        except ValueError:
            base_date = datetime.now() + timedelta(days=1)

    horarios_parsed = []
    for h in horarios:
        parts = h.strip().split(":")
        horarios_parsed.append((int(parts[0]), int(parts[1])))

    agenda = []
    dia_atual = base_date
    idx_horario = 0

    for item in itens:
        h, m = horarios_parsed[idx_horario]
        dt = datetime(dia_atual.year, dia_atual.month, dia_atual.day, h, m)
        agenda.append({**item, "data_hora": dt})

        idx_horario += 1
        if idx_horario >= len(horarios_parsed):
            idx_horario = 0
            dia_atual += timedelta(days=intervalo_dias)

    return agenda


def focar_instagram():
    logger.info("Ativando aplicativo do Instagram...")
    subprocess.run(["explorer.exe", f"shell:AppsFolder\\{APP_ID_WINDOWS}"], check=False)
    time.sleep(3.0)

    try:
        from ctypes import wintypes
        insta_hwnd = None
        def enum_proc(hwnd, lparam):
            nonlocal insta_hwnd
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buff = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buff, length + 1)
                    if "instagram" in buff.value.lower():
                        insta_hwnd = hwnd
            return True
        EnumProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows(EnumProc(enum_proc), 0)

        if insta_hwnd:
            user32.ShowWindow(insta_hwnd, 3) # SW_MAXIMIZE
            user32.SetForegroundWindow(insta_hwnd)
    except Exception as e:
        pass

    time.sleep(1.0)
    # Apenas um clique na barra de títulos para garantir o foco (duplo clique estava desmaximizando)
    pyautogui.click(800, 75)
    time.sleep(1.0)
    pyautogui.press("escape")
    time.sleep(0.5)


def localizar_botao_avancar():
    """Busca o botão 'Avançar' na tela para descobrir a coordenada exata dinamicamente."""
    logger.info("Procurando botão 'Avançar' na tela...")
    template_path = Path(__file__).parent / "template_avancar.png"
    if not template_path.exists():
        logger.warning("template_avancar.png não encontrado! Usando coordenada de fallback.")
        return (1462, 177) # Fallback antigo
        
    try:
        # Busca com 80% de confiança para tolerar pequenas mudanças
        pos = pyautogui.locateCenterOnScreen(str(template_path), confidence=0.8)
        if pos:
            logger.info(f"Botão 'Avançar' encontrado em: {pos.x}, {pos.y}")
            return (pos.x, pos.y)
    except Exception as e:
        logger.warning(f"Erro ao localizar imagem: {e}")
        
    logger.warning("Não encontrou o botão na tela. Usando coordenada de fallback.")
    return (1462, 177)


def agendar_publicacao(post, index, total, tempo_espera=10):
    global COORD_AVANCAR
    
    nome = post["nome"]
    dt = post["data_hora"]
    caminho_img = str(post["imagem"].resolve())
    legenda = post["legenda"]

    logger.info(f"[{index}/{total}] Iniciando agendamento de '{nome}'...")

    pyautogui.press("escape")
    time.sleep(0.5)

    # 1. Clicar em Criar (+)
    pyautogui.click(COORD_CRIAR)
    time.sleep(1.0)

    # 2. Clicar em Postar
    pyautogui.click(COORD_POSTAR)
    time.sleep(2.0)

    # 3. Clicar em Selecionar do computador
    pyautogui.click(COORD_SELECIONAR)
    time.sleep(2.0)

    # 4. Inserir arquivo
    pyperclip.copy(caminho_img)
    time.sleep(0.4)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.6)
    pyautogui.press("enter")
    logger.info("Imagem carregada no modal. Aguardando processamento...")
    time.sleep(4.0)

    # 5. Avançar tela de Corte
    # Localiza dinamicamente pois a largura do modal depende da foto
    coord_corte = localizar_botao_avancar()
    pyautogui.click(coord_corte)
    logger.info("Avançou tela de corte")
    time.sleep(2.5)

    # 6. Avançar tela de Filtros (Edição)
    # ATENÇÃO: O modal EXPANDE para mostrar os filtros, então o botão Avançar MUDA DE LUGAR!
    # Precisamos localizar o botão novamente.
    coord_filtros = localizar_botao_avancar()
    pyautogui.click(coord_filtros)
    logger.info("Avançou tela de filtros (edição)")
    time.sleep(2.5)

    # 7. Inserir legenda
    # A tela final tem o mesmo tamanho da tela de Filtros. 
    # A caixa de legenda fica relativa ao botão Avançar atual (X-212, Y+143)
    coord_legenda = (coord_filtros[0] - 212, coord_filtros[1] + 143)
    pyautogui.click(coord_legenda)
    time.sleep(0.4)
    pyperclip.copy(legenda)
    time.sleep(0.4)
    pyautogui.hotkey("ctrl", "v")
    logger.info("Legenda colada.")
    time.sleep(1.0)

    # 8. Ativar Programar conteúdo
    # O toggle fica na mesma coluna do botão Avançar atual, lá embaixo (X-12, Y+633)
    coord_toggle = (coord_filtros[0] - 12, coord_filtros[1] + 633)
    pyautogui.click(coord_toggle)
    logger.info(f"Programação ativada para {dt.strftime('%d/%m/%Y às %H:%M')}")
    time.sleep(1.5)

    # 9. Clicar em Programar (O botão final fica EXATAMENTE no lugar do botão Avançar)
    pyautogui.click(coord_filtros)
    logger.info("Clicou em 'Programar'! Aguardando...")

    time.sleep(tempo_espera)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    diretorio_base = Path(__file__).resolve().parent
    cfg = carregar_configuracao(diretorio_base / "config_agendamento.json")

    pasta_a_postar = diretorio_base / cfg.get("pasta_origem", "../a postar")
    pasta_postado = diretorio_base / cfg.get("pasta_destino", "../postado")

    itens = obter_pastas_a_postar(pasta_a_postar)
    if not itens:
        print("\n[OK] Não há pastas para postar.")
        return

    agenda = gerar_calendario(itens, data_inicio_str=cfg.get("data_inicio", "amanha"), horarios=cfg.get("horarios", ["18:00"]), intervalo_dias=cfg.get("intervalo_dias", 1))
    total = len(agenda)

    if args.dry_run:
        print("[MODO SIMULAÇÃO]")
        return

    print("Iniciando em 5 segundos...")
    time.sleep(5)
    focar_instagram()

    for i, post in enumerate(agenda, 1):
        try:
            agendar_publicacao(post, i, total, cfg.get("tempo_espera_pos_programar", 10))
            if cfg.get("mover_apos_agendar", True):
                pasta_postado.mkdir(parents=True, exist_ok=True)
                destino = pasta_postado / post["pasta"].name
                if destino.exists(): destino = pasta_postado / f"{post['pasta'].name}_{int(time.time())}"
                shutil.move(str(post["pasta"]), str(destino))
            print(f"Sucesso: {post['nome']}")
        except Exception as e:
            logger.error(f"Erro em {post['nome']}: {e}")
        time.sleep(2.0)

if __name__ == "__main__":
    main()
