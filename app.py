import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime
import smtplib
import ssl
from email.message import EmailMessage
import os
from dotenv import load_dotenv 

load_dotenv()

URL_PRODUTO = "https://www.mercadolivre.com.br/apple-iphone-13-128-gb-meia-noite-distribuidor-autorizado/p/MLB19615335"
MEU_ORCAMENTO = 7000.00
EMAIL_ORIGEM = os.getenv('EMAIL_USER') or ""
SENHA_APP = os.getenv('EMAIL_PASS') or ""
EMAIL_DESTINO = os.getenv('EMAIL_USER')

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def enviar_email_alerta(preco_encontrado):
    try:
        msg = EmailMessage()
        msg['Subject'] = f'🚨ALERTA DE PROMOÇÃO: R$ {preco_encontrado}!'
        msg['From'] = EMAIL_ORIGEM
        msg['To'] = EMAIL_DESTINO
        
        conteudo = f"""
        Olá!
        
        O produto que você estava monitorando baixou de preço!
        
        Preço Atual: R$ {preco_encontrado}
        Sua Meta: R$ {MEU_ORCAMENTO}
        
        Link para comprar: {URL_PRODUTO}
        
        Att,
        Seu Bot Python
        """
        msg.set_content(conteudo)

        # Conectar ao servidor do Gmail (SSL)
        contexto = ssl.create_default_context()
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=contexto, local_hostname='localhost') as smtp:
            smtp.login(EMAIL_ORIGEM, SENHA_APP)
            smtp.send_message(msg)
            print("E-mail de alerta enviado com sucesso!")

    except Exception as e:
        print(f"Erro ao enviar e-mail: {e}")

print("Iniciando o bot (Ctrl+C para parar)")

ja_enviei_email = False 

while True:
    try:
        agora = datetime.now().strftime("%H:%M:%S")
        print(f"\n[{agora}] Verificando...")

        resposta = requests.get(URL_PRODUTO, headers=headers)

        if resposta.status_code == 200:
            site = BeautifulSoup(resposta.text, 'html.parser')
            elemento_preco = site.find('span', class_='andes-money-amount__fraction')

            if elemento_preco:
                texto_limpo = elemento_preco.text.replace('.', '')
                preco_final = float(texto_limpo)
                
                print(f"Preço: R$ {preco_final}")

                if preco_final <= MEU_ORCAMENTO and not ja_enviei_email:
                    print("🚨 OPA! ESTÁ BARATO! ENVIANDO E-MAIL...")
                    enviar_email_alerta(preco_final)
                    ja_enviei_email = True
                
                elif preco_final > MEU_ORCAMENTO:
                    print("Ainda caro...")
                    ja_enviei_email = False
            
            else:
                print("Elemento de preço não achado.")
        else:
            print("Erro conexão.")

        time.sleep(60) 

    except Exception as e:
        print(f"Erro no loop: {e}")
        time.sleep(60)