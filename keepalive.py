import os
import json
from playwright.sync_api import sync_playwright

# Lista de sites a manter acordados.
# Pode configurar via variável de ambiente SITES_JSON (uma lista de objetos)
# ou editar diretamente aqui como fallback.
DEFAULT_SITES = [
    {"name": "caixa_empresarial", "url": "https://dashboard-caixa-empresarial.streamlit.app/", "username": "JRTS", "password": "JRTS1234"},
    {"name": "caixa_basico", "url": "https://dashboard-caixa-basico.streamlit.app/", "username": "demo_basico", "password": "demo123"},
    {"name": "caixa_medium", "url": "https://dashboard-caixa-medium.streamlit.app/", "username": "demo_pro", "password": "demo456"},
    {"name": "data_byte", "url": "https://data-byte-projeto-do-ano.streamlit.app/", "username": "demo_pro", "password": "demo456"},
    {"name": "data_byte", "url": "https://dashboard-caixa-empresarial-sauro.streamlit.app/", "username": "SAURO", "password": "SAURO1234"},
]


def load_sites():
    raw = os.environ.get("SITES_JSON")
    if raw:
        return json.loads(raw)
    return DEFAULT_SITES


def visit_site(page, site):
    name = site["name"]
    url = site["url"]
    username = site.get("username") or os.environ.get(f"USERNAME_{name.upper()}")
    password = site.get("password") or os.environ.get(f"PASSWORD_{name.upper()}")

    print(f"\n=== {name}: abrindo {url} ===")
    page.goto(url, timeout=60000, wait_until="networkidle")

    # 1. Botão de "acordar" o app, se estiver dormindo
    try:
        wake_button = page.get_by_text("Yes, get this app back up!", exact=False)
        wake_button.wait_for(timeout=8000)
        print(f"{name}: estava dormindo, clicando para acordar...")
        wake_button.click()
        page.wait_for_timeout(15000)
    except Exception:
        print(f"{name}: já estava acordado (ou botão não apareceu).")

    # 2. Campo de usuário + senha, se houver
    if password:
        try:
            senha_input = page.locator('input[type="password"]')
            senha_input.wait_for(timeout=10000)

            if username:
                # tenta achar um campo de texto/usuário antes do campo de senha
                try:
                    user_input = page.locator(
                        'input[type="text"], input[aria-label*="sername" i], input[aria-label*="ogin" i], input[aria-label*="suário" i]'
                    ).first
                    user_input.wait_for(timeout=5000)
                    user_input.fill(username)
                    print(f"{name}: usuário preenchido.")
                except Exception:
                    print(f"{name}: campo de usuário não encontrado, seguindo só com senha.")

            senha_input.fill(password)
            senha_input.press("Enter")
            print(f"{name}: senha preenchida.")
            page.wait_for_timeout(6000)
        except Exception:
            print(f"{name}: campo de senha não encontrado (ou já autenticado).")

    # 3. Mantém a página aberta um pouco para a visita "contar" de verdade
    page.wait_for_timeout(8000)
    print(f"{name}: visita concluída.")


def run():
    sites = load_sites()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for site in sites:
            page = browser.new_page()
            try:
                visit_site(page, site)
            except Exception as e:
                print(f"{site['name']}: ERRO -> {e}")
            finally:
                page.close()
        browser.close()


if __name__ == "__main__":
    run()
