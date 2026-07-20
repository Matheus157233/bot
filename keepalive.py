import os
import time
from playwright.sync_api import sync_playwright

URL = os.environ["STREAMLIT_URL"]  # ex: https://seu-app.streamlit.app
PASSWORD = os.environ.get("DASHBOARD_PASSWORD")  # opcional

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print(f"Abrindo {URL}")
        page.goto(URL, timeout=60000, wait_until="networkidle")

        # 1. Se o app estiver dormindo, aparece o botão de acordar
        try:
            wake_button = page.get_by_text("Yes, get this app back up!", exact=False)
            wake_button.wait_for(timeout=8000)
            print("App estava dormindo. Clicando para acordar...")
            wake_button.click()
            page.wait_for_timeout(15000)  # dá tempo do app subir
        except Exception:
            print("App já estava acordado (ou botão não apareceu).")

        # 2. Se o dashboard tiver campo de senha, preenche
        if PASSWORD:
            try:
                senha_input = page.locator('input[type="password"]')
                senha_input.wait_for(timeout=8000)
                senha_input.fill(PASSWORD)
                senha_input.press("Enter")
                print("Senha preenchida.")
                page.wait_for_timeout(5000)
            except Exception:
                print("Campo de senha não encontrado (ou já autenticado).")

        # 3. Mantém a aba aberta um pouco para a visita "contar" de verdade
        page.wait_for_timeout(10000)
        browser.close()
        print("Visita concluída.")

if __name__ == "__main__":
    run()
