# link_log.py
import os
import json
import requests
import html
from typing import Optional
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes, Application

LOG_FILE = "bot.log"
TELEGRAPH_TOKEN = os.getenv("TELEGRAPH_TOKEN", "")


def criar_link_telegraph(conteudo: str) -> Optional[str]:
    """
    Cria uma página no telegra.ph com o conteúdo (formato adequado).
    Retorna a URL da página em caso de sucesso, ou None em caso de erro.
    """
    url_api = "https://api.telegra.ph/createPage"

    if not conteudo.strip():
        print("⚠️ Conteúdo do log vazio. Não enviando para Telegraph.")
        return None

    # Monta os nodes
    content_nodes = [{"tag": "pre", "children": [conteudo]}]
    payload = {
        "title": "Logs do Bot",
        "author_name": "QuizBot",
        "content": json.dumps(content_nodes),
        "return_content": False,
    }
    if TELEGRAPH_TOKEN:
        payload["access_token"] = TELEGRAPH_TOKEN

    try:
        resp = requests.post(url_api, data=payload, timeout=30)
        resp.raise_for_status()
        result = resp.json()

        if result.get("ok") and "result" in result and "url" in result["result"]:
            return result["result"]["url"]
        else:
            print(f"❌ Telegraph API error: {result.get('error', 'Resposta inválida')}")
            return None

    except requests.exceptions.HTTPError as http_err:
        print(f"❌ Erro HTTP ao criar página: {http_err.response.status_code} - {http_err.response.text}")
        return None
    except Exception as e:
        print("❌ Erro ao criar página no telegra.ph:", e)
        return None


async def comando_log(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler do comando /log:
    - Lê bot.log
    - Envia para Telegra.ph
    - Responde SOMENTE com o link (HTML com escape)
    - Apaga o log antigo e recria novo com um cabeçalho
    """
    try:
        # Lê conteúdo do log
        if not os.path.exists(LOG_FILE):
            await update.message.reply_text("⚠️ Arquivo de log não encontrado.")
            return

        with open(LOG_FILE, "r", encoding="utf-8") as f:
            conteudo = f.read()

        log_vazio_str = "=== Novo registro de log iniciado ==="
        if not conteudo.strip() or conteudo.strip() == log_vazio_str:
            await update.message.reply_text("⚠️ O log está vazio ou contém apenas o cabeçalho inicial.")
            return

        # Cria o link no telegra.ph
        link = criar_link_telegraph(conteudo)

        if link:
            link_escaped = html.escape(link)
            mensagem = f'📜 Últimos registros do log:\n<a href="{link_escaped}">Abrir no Telegra.ph</a>'
            await update.message.reply_text(mensagem, parse_mode="HTML")

            # Reseta log
            with open(LOG_FILE, "w", encoding="utf-8") as f:
                f.write("=== Novo registro de log iniciado ===\n")
        else:
            await update.message.reply_text("❌ Erro ao criar link no Telegra.ph (veja console para detalhes).")

    except Exception as e:
        print("❌ Erro no comando /log:", e)
        await update.message.reply_text(f"❌ Erro inesperado ao gerar o log: {e}")


def registrar_handlers(app: Application):
    """Registra o handler /log no Application"""
    app.add_handler(CommandHandler("log", comando_log))