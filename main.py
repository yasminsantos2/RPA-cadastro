import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


LOGIN_URL = "https://br.shein.com/user/auth/login?direction=nav"


def criar_driver(headless=False):
    options = webdriver.ChromeOptions()

    if headless:
        options.add_argument("--headless=new")

    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--lang=pt-BR")
    options.add_argument("--disable-notifications")

    driver = webdriver.Chrome(options=options)
    return driver


def wait_clickable(driver, by, value, timeout=15):
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, value))
    )


def wait_present(driver, by, value, timeout=15):
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((by, value))
    )


def existe_texto(driver, textos):
    html = driver.page_source.lower()
    return any(t.lower() in html for t in textos)


def login_shein(email, senha, headless=False):
    driver = criar_driver(headless=headless)

    try:
        driver.get(LOGIN_URL)

        # Campo de e-mail/celular identificado no HTML enviado
        campo_login = wait_present(driver, By.ID, "continue-alias-input", timeout=20)
        campo_login.clear()
        campo_login.send_keys(email)

        # Botão CONTINUAR identificado no HTML enviado
        botao_continuar = wait_clickable(
            driver,
            By.CSS_SELECTOR,
            "button.page__login_mainButton",
            timeout=20
        )
        botao_continuar.click()

        time.sleep(3)

        # Tenta localizar o campo de senha na próxima etapa
        senha_selectors = [
            (By.CSS_SELECTOR, "input[type='password']"),
            (By.NAME, "password"),
            (By.ID, "password"),
            (By.CSS_SELECTOR, "input[autocomplete='current-password']")
        ]

        campo_senha = None
        for by, selector in senha_selectors:
            try:
                campo_senha = WebDriverWait(driver, 6).until(
                    EC.presence_of_element_located((by, selector))
                )
                break
            except TimeoutException:
                continue

        if not campo_senha:
            print("Campo de senha não apareceu automaticamente.")
            print("Pode haver mudança de etapa, validação extra ou fluxo diferente.")
            input("Se a senha aparecer manualmente na tela, pressione Enter para continuar...")
            for by, selector in senha_selectors:
                try:
                    campo_senha = driver.find_element(by, selector)
                    break
                except Exception:
                    continue

        if not campo_senha:
            raise Exception("Não foi possível localizar o campo de senha.")

        campo_senha.clear()
        campo_senha.send_keys(senha)

        # Tenta clicar no botão principal novamente
        try:
            botao_login = wait_clickable(
                driver,
                By.CSS_SELECTOR,
                "button.page__login_mainButton",
                timeout=8
            )
            botao_login.click()
        except TimeoutException:
            campo_senha.send_keys(Keys.ENTER)

        time.sleep(5)

        # Tratamento manual para validações extras
        if existe_texto(driver, ["captcha", "verify", "verification", "código", "code"]):
            print("Validação extra detectada.")
            print("Conclua manualmente na janela do navegador.")
            input("Depois que terminar, pressione Enter...")

        print("URL atual:", driver.current_url)
        print("Título atual:", driver.title)

        # Heurística simples de sucesso
        if "login" not in driver.current_url.lower():
            print("Login possivelmente realizado com sucesso.")
            return True

        if not existe_texto(driver, ["já sou cliente", "registrar", "continuar"]):
            print("Login possivelmente realizado com sucesso.")
            return True

        print("Não foi possível confirmar o login automaticamente.")
        return False

    finally:
        input("Pressione Enter para fechar o navegador...")
        driver.quit()


if __name__ == "__main__":
    EMAIL = "seu_email@exemplo.com"
    SENHA = "sua_senha"

    sucesso = login_shein(EMAIL, SENHA, headless=False)
    print("Resultado:", sucesso)
    