import asyncio
import random
import logging
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

import jogadores
import ia_quiz  # 👈 agora usa IA em vez de quiz normal

logger = logging.getLogger(__name__)

timer_task = None


async def quiz_timer(context: ContextTypes.DEFAULT_TYPE, hora_inicio: int, hora_fim: int):
    logger.info("⏳ Timer de Quiz iniciado.")

    while True:
        agora = datetime.now()
        inicio = agora.replace(hour=hora_inicio, minute=0, second=0, microsecond=0)
        fim = agora.replace(hour=hora_fim, minute=0, second=0, microsecond=0)

        if agora > fim:
            esperar = (inicio + timedelta(days=1)) - agora
            await asyncio.sleep(esperar.total_seconds())
            continue

        if agora < inicio:
            esperar = (inicio - agora).total_seconds()
            await asyncio.sleep(esperar)
            continue

        delay = random.randint(300, 1800)  # entre 5 e 30 min
        logger.info(f"🎲 Aguardando {delay//60} min para o próximo quiz...")
        await asyncio.sleep(delay)

        # coleta os chats direto do players.json (igual ao broadcast.py)
        dados = jogadores.carregar_jogadores()
        chats = set()
        for _, player_data in dados.items():
            for key in ("grupo_id", "chat_id", "grupo", "chat"):
                if key in player_data:
                    try:
                        chats.add(int(player_data[key]))
                    except Exception:
                        pass
                    break

        if not chats:
            logger.warning("Nenhum chat válido encontrado para enviar quiz.")
            continue

        # envia quiz de tema "popular" para todos os chats
        for chat_id in chats:
            try:
                await ia_quiz.gerar_quiz_ia(context, chat_id, tema="popular")
                logger.info(f"✅ Quiz IA enviado para chat {chat_id}")
            except Exception as e:
                logger.error(f"Erro ao enviar quiz IA para {chat_id}: {e}")


async def start_timer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global timer_task
    if timer_task and not timer_task.done():
        await update.message.reply_text("⚠️ O timer já está rodando!")
        return

    try:
        hora_inicio = int(context.args[0])
        hora_fim = int(context.args[1])
    except (IndexError, ValueError):
        await update.message.reply_text("❌ Use: /start_timer <hora_início> <hora_fim>\nEx: /start_timer 9 22")
        return

    timer_task = asyncio.create_task(quiz_timer(context, hora_inicio, hora_fim))
    await update.message.reply_text(f"⏳ Timer iniciado! Postando quizzes entre {hora_inicio}h e {hora_fim}h.")


async def stop_timer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global timer_task
    if timer_task:
        timer_task.cancel()
        timer_task = None
        await update.message.reply_text("🛑 Timer parado com sucesso.")
    else:
        await update.message.reply_text("⚠️ Nenhum timer ativo.")


def registrar_handlers(app):
    app.add_handler(CommandHandler("start_timer", start_timer))
    app.add_handler(CommandHandler("stop_timer", stop_timer))