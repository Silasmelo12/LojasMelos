import os
import re
import sys
import time
import json
import shutil
import logging
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("agendamento_invisivel.log", mode="a", encoding="utf-8")
    ]
)
logger = logging.getLogger("PlaywrightInstagram")

CURSOR_JS = """
(() => {
  if (window.__cursorRobo) return;
  window.__cursorRobo = true;
  const montar = () => {
    if (!document.body) { return setTimeout(montar, 50); }
    const cur = document.createElement('div');
    cur.style.cssText = 'position:fixed;z-index:2147483647;pointer-events:none;width:22px;height:22px;' +
      'margin:-11px 0 0 -11px;border-radius:50%;background:rgba(255,0,0,0.55);border:2px solid #fff;' +
      'box-shadow:0 0 6px 2px rgba(255,0,0,0.8);left:-100px;top:-100px;transition:left .08s,top .08s;';
    document.body.appendChild(cur);
    const st = document.createElement('style');
    st.textContent = '@keyframes roboPulso{from{transform:scale(.5);opacity:1}to{transform:scale(3);opacity:0}}';
    document.head.appendChild(st);
    document.addEventListener('mousemove', e => { cur.style.left = e.clientX + 'px'; cur.style.top = e.clientY + 'px'; }, true);
    document.addEventListener('mousedown', e => {
      const r = document.createElement('div');
      r.style.cssText = 'position:fixed;z-index:2147483647;pointer-events:none;width:30px;height:30px;margin:-15px 0 0 -15px;' +
        'border-radius:50%;border:3px solid #ff0000;left:' + e.clientX + 'px;top:' + e.clientY + 'px;animation:roboPulso .7s ease-out forwards;';
      document.body.appendChild(r);
      setTimeout(() => r.remove(), 800);
    }, true);
  };
  montar();
})();
"""

def carregar_configuracao(caminho_config: Path):
    padrao = {
        "pasta_origem": "../a postar",
        "pasta_destino": "../postado",
        "data_inicio": "1_semana",
        "horarios": ["09:00"],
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
        if not item.is_dir(): continue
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
                "legenda": leg_texto
            })
    return itens

def gerar_calendario(itens, data_inicio_str="1_semana", horarios=None, intervalo_dias=1):
    if not horarios: horarios = ["09:00"]
    if data_inicio_str.lower() in ["amanha", "amanhã", "tomorrow"]:
        base_date = datetime.now() + timedelta(days=1)
    elif data_inicio_str.lower() in ["hoje", "today"]:
        base_date = datetime.now()
    elif data_inicio_str.lower() in ["1_semana", "uma_semana", "1 semana", "uma semana"]:
        base_date = datetime.now() + timedelta(days=7)
    else:
        try: base_date = datetime.strptime(data_inicio_str, "%Y-%m-%d")
        except ValueError: base_date = datetime.now() + timedelta(days=7)
    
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

MESES_PT = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
            "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]

def programar_data_hora(page, dt):
    """Liga 'Programar conteúdo' e define data e hora (confere o resultado)."""
    # 1) Liga o switch da linha "Programar conteúdo"
    rotulo = page.locator("span:text-is('Programar conteúdo')").first
    rotulo.wait_for(state="visible", timeout=30000)
    switch = rotulo.locator("xpath=ancestor::div[.//input[@role='switch']][1]").locator("input[role=switch]").first
    if not switch.is_checked():
        switch.evaluate("e => e.click()")
    page.wait_for_selector("text=Hora", timeout=20000)

    # 2) Data: abre o calendário e navega até o mês certo
    botao_data = page.locator("div[role=button][aria-haspopup='dialog']").filter(has_text=re.compile(r"\d{4}")).first
    botao_data.scroll_into_view_if_needed()
    botao_data.click()
    cabecalho = page.locator("text=/^[a-zç]+ de \\d{4}$/i").first
    cabecalho.wait_for(state="visible", timeout=20000)
    calendario = cabecalho.locator("xpath=ancestor::div[.//*[normalize-space(text())='Dom']][1]")
    for _ in range(36):
        nome_mes, ano = cabecalho.inner_text().strip().lower().split(" de ")
        atual = int(ano) * 12 + MESES_PT.index(nome_mes)
        alvo = dt.year * 12 + (dt.month - 1)
        if atual == alvo:
            break
        setas = calendario.locator("svg")
        setas.nth(-1 if alvo > atual else 0).click()
        time.sleep(0.6)
    else:
        raise RuntimeError("Não conseguiu navegar até o mês desejado no calendário.")
    calendario.get_by_text(str(dt.day), exact=True).first.click()
    time.sleep(0.8)

    # 3) Hora e minuto
    for rotulo_campo, valor in (("Hours", f"{dt.hour:02d}"), ("Minutes", f"{dt.minute:02d}")):
        campo = page.locator(f"input[aria-label='{rotulo_campo}']").first
        campo.scroll_into_view_if_needed()
        campo.click()
        page.keyboard.press("Control+A")
        page.keyboard.type(valor, delay=80)
        page.keyboard.press("Tab")
        time.sleep(0.3)

    # 4) Confere o que ficou na tela
    texto_data = botao_data.inner_text()
    bloco_hora = page.locator("input[aria-label='Hours']").first.locator(
        "xpath=ancestor::div[.//input[@aria-label='Minutes']][1]").inner_text()
    numeros = re.findall(r"\d+", bloco_hora)
    hora_lida, min_lido = (numeros + ["", ""])[:2]
    logger.info(f"Conferência na tela -> data: '{texto_data.strip()}' | hora: {hora_lida}:{min_lido}")
    if not (hora_lida.zfill(2) == f"{dt.hour:02d}" and min_lido.zfill(2) == f"{dt.minute:02d}"
            and re.search(rf"\b{dt.day}\b", texto_data) and str(dt.year) in texto_data):
        raise RuntimeError(f"Data/hora não conferem com o esperado ({dt:%d/%m/%Y %H:%M}). Cancelado.")

def executar_agendamento(page, post, index, total, tempo_espera):
    nome = post["nome"]
    dt = post["data_hora"]
    caminho_img = str(post["imagem"].resolve())
    legenda = post["legenda"]

    logger.info(f"[{index}/{total}] Iniciando post invisível: {nome}")

    # Abre Criar > Postar com tentativas.
    # Usamos uma página LEVE (sem o feed de vídeos/fotos), pois a home do Instagram deixava
    # o navegador tão pesado que cada comando demorava muitos segundos e o menu se perdia.
    menu_aberto = False
    for tentativa in range(1, 4):
        page.goto("https://www.instagram.com/accounts/edit/")
        page.wait_for_selector("svg[aria-label='Novo post']", timeout=40000)

        page.locator("svg[aria-label='Novo post']").locator("xpath=../..").click()
        item_postar = page.locator("span:text-is('Postar'):visible").first
        try:
            item_postar.wait_for(state="visible", timeout=20000)
            item_postar.click()
            page.wait_for_selector("text=Selecionar do computador", timeout=20000)
            menu_aberto = True
            break
        except Exception as e:
            logger.warning(f"Tentativa {tentativa}/3 de abrir 'Postar' falhou: {str(e).splitlines()[0]}")

    if not menu_aberto:
        raise RuntimeError("Não conseguiu abrir a janela 'Criar novo post'.")
    
    # Aguarda o botão Selecionar do computador
    page.wait_for_selector("text=Selecionar do computador", timeout=10000)
    
    # Faz o upload interceptando o file chooser
    with page.expect_file_chooser() as fc_info:
        page.locator("text=Selecionar do computador").click()
    file_chooser = fc_info.value
    file_chooser.set_files(caminho_img)
    
    logger.info("Imagem carregada no DOM. Aguardando processamento...")
    page.wait_for_selector("text=Avançar", timeout=10000)
    
    # Tela de Corte -> Avançar
    page.locator("text=Avançar").first.click()
    time.sleep(1)
    
    # Tela de Filtros -> Avançar
    page.locator("text=Avançar").first.click()
    time.sleep(1)
    
    # Tela de Legenda
    campo_legenda = page.locator(
        "div[aria-label^='Adicione uma legenda'], div[aria-label^='Escreva uma legenda']"
    ).first
    campo_legenda.wait_for(state="visible", timeout=30000)
    campo_legenda.fill(legenda)
    logger.info("Legenda preenchida.")
    
    # Programação: liga "Programar conteúdo", escolhe data/hora e confere antes de confirmar
    programar_data_hora(page, dt)
    logger.info(f"Programação definida para {dt.strftime('%d/%m/%Y às %H:%M')}")

    # Botão final: depois de ligar "Programar conteúdo" o botão do topo vira "Programar".
    # SEGURANÇA: nunca clicamos em "Compartilhar" (isso publicaria na hora).
    btn_final = page.locator("div[role=dialog] :text-is('Programar'):visible").first
    btn_final.wait_for(state="visible", timeout=20000)
    if page.locator("div[role=dialog] :text-is('Compartilhar'):visible").count() > 0:
        raise RuntimeError("Botão 'Compartilhar' ainda visível: a programação não foi ativada. Cancelado para não publicar na hora.")
    btn_final.click()
    logger.info("Botão 'Programar' clicado! Aguardando confirmação...")
    try:
        page.wait_for_selector("text=/programad/i", timeout=40000)
    except Exception:
        pass
    time.sleep(tempo_espera)

def main():
    diretorio_base = Path(__file__).resolve().parent
    cfg = carregar_configuracao(diretorio_base / "config_agendamento.json")

    pasta_a_postar = diretorio_base / cfg.get("pasta_origem", "../a postar")
    pasta_postado = diretorio_base / cfg.get("pasta_destino", "../postado")

    itens = obter_pastas_a_postar(pasta_a_postar)
    if not itens:
        print("\n[OK] Não há pastas para postar.")
        return

    agenda = gerar_calendario(itens, data_inicio_str=cfg.get("data_inicio", "1_semana"), horarios=cfg.get("horarios", ["09:00"]), intervalo_dias=cfg.get("intervalo_dias", 1))
    total = len(agenda)

    print("\nINICIANDO MODO INVISÍVEL COM PLAYWRIGHT\n")
    user_data_dir = os.path.abspath(diretorio_base / "perfil_navegador")

    if not os.path.exists(user_data_dir):
        print("PERFIL NÃO ENCONTRADO! Você precisa rodar o arquivo 'login_instagram.py' uma vez antes.")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False, # Alterado para False para que o usuário possa ver a mágica acontecendo
            viewport=None,
            args=["--start-maximized"],
            locale='pt-BR',
            timezone_id='America/Sao_Paulo'
        )
        # Bloqueia vídeos/imagens vindos da rede (feed etc.) para o navegador ficar leve e responsivo.
        # Não afeta o upload: a imagem do post vem do seu computador.
        browser.route("**/*", lambda route: route.abort() if route.request.resource_type in ("media", "image") else route.continue_())

        # Cursor visual: bolinha vermelha que segue o "mouse" do robô + anel animado a cada clique
        browser.add_init_script(CURSOR_JS)
        page = browser.pages[0]
        
        # Verifica se está logado
        page.goto("https://www.instagram.com/accounts/edit/")
        try:
            page.wait_for_selector("svg[aria-label='Novo post']", timeout=40000)
            print("Login verificado com sucesso!\n")
        except Exception:
            print("ERRO: Sessão inválida ou não logado. Feche e rode o 'login_instagram.py' novamente.")
            browser.close()
            return

        for i, post in enumerate(agenda, 1):
            try:
                executar_agendamento(page, post, i, total, cfg.get("tempo_espera_pos_programar", 15))
                
                if cfg.get("mover_apos_agendar", True):
                    pasta_postado.mkdir(parents=True, exist_ok=True)
                    destino = pasta_postado / post["pasta"].name
                    if destino.exists(): destino = pasta_postado / f"{post['pasta'].name}_{int(time.time())}"
                    shutil.move(str(post["pasta"]), str(destino))
                print(f"✅ Sucesso: {post['nome']}")
            except Exception as e:
                logger.error(f"Erro em {post['nome']}: {e}")
            time.sleep(2.0)
            
        browser.close()
        
    print("\n[AGENDAMENTO INVISÍVEL CONCLUÍDO!]")

if __name__ == "__main__":
    main()
