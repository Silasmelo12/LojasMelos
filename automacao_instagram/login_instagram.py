from playwright.sync_api import sync_playwright
import time
import os

def main():
    print("Iniciando Playwright para o primeiro login...")
    user_data_dir = os.path.abspath("perfil_navegador")
    
    with sync_playwright() as p:
        # Lança o navegador visível para o usuário logar
        browser = p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,
            viewport={'width': 1280, 'height': 800}
        )
        
        page = browser.pages[0]
        page.goto("https://www.instagram.com/")
        
        print("\n" + "="*60)
        print("POR FAVOR, FAÇA O LOGIN NO INSTAGRAM NA JANELA QUE ABRIU!")
        print("Quando você terminar o login e ver a tela inicial, feche o navegador.")
        print("="*60 + "\n")
        
        # Espera o navegador ser fechado pelo usuário
        try:
            page.wait_for_event("close", timeout=0)
        except Exception:
            pass
            
        print("Login salvo com sucesso no perfil invisível!")

if __name__ == "__main__":
    main()
