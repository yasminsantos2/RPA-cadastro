# Bot de Login SHEIN com Selenium

Projeto simples de automação em Python para acessar a tela de login da SHEIN usando Selenium.

## Tecnologias
- Python
- Selenium
- Google Chrome

## Funcionalidade
O script realiza o fluxo inicial de autenticação:
- abre a página de login da SHEIN
- preenche e-mail ou celular
- clica em continuar
- tenta localizar o campo de senha
- envia a senha
- trata manualmente possíveis validações extras

## Como executar

### 1. Criar e ativar o ambiente virtual
```bash
python -m venv venv
