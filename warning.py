import json
import os
import logging
from telegram import Update
from telegram.ext import ContextTypes, PollAnswerHandler, Application

logger = logging.getLogger(__name__)
ARQUIVO = "players.json"


def carregar_jogadores():
    """Carrega jogadores do arquivo JSON, mesmo se estiver vazio ou não existir."""
    if os.path.exists(ARQUIVO):
        try:
            with open(ARQUIVO, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}


async def verificar_jogador(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Verifica se o usuário que respondeu ao quiz está registrado.
    Se não estiver, envia aviso direto (DM) para o usuário e retorna.
    """
    try:
        answer = update.poll_answer
        user = answer.user
        poll_id = answer.poll_id
        logger.info("[WARNING] PollAnswer received: poll_id=%s user=%s(%s) option_ids=%s",
                    poll_id, user.id, getattr(user, "username", None), answer.option_ids)

        jogadores = carregar_jogadores()

        if str(user.id) not in jogadores:
            mencao = f"@{user.username}" if getattr(user, "username", None) else user.first_name
            # envia DM para o usuário (usamos user.id)
            try:
                await context.bot.send_message(
                    chat_id=user.id,
                    text=f"❌ {mencao}, você precisa usar /join para entrar no jogo antes de votar! Seu voto NÃO será contabilizado."
                )
                logger.info("[WARNING] Notified unregistered user %s via DM", user.id)
            except Exception as e:
                logger.exception("[WARNING] Falha ao enviar DM ao usuário %s: %s", user.id, e)
            return

        # se registrado, não faz nada — pontos.py cuidará do resto
        return

    except Exception as e:
        logger.exception("[WARNING] Erro ao verificar jogador: %s", e)


def registrar_handlers(app: Application):
    """Registra o handler que verifica jogadores antes de votar no quiz."""
    app.add_handler(PollAnswerHandler(verificar_jogador))