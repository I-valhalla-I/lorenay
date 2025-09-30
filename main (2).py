import random
import json
import logging
import sys
import traceback
from telegram import Update, Poll
from telegram.ext import Application, CommandHandler, ContextTypes

import jogadores
import pontos
import broadcast
import ranking
import logs
import ia_quiz
import link_log
import timer_post   # 👈 Novo módulo importado

# 🔑 Token do bot
TOKEN = "7978510390:AAFqVK-7LymX4T3vr3k9vTFupsjdnk-rRXk"

# ---------- Função para salvar logs em arquivo ----------
def salvar_log(msg: str):
    with open("bot.log", "a", encoding="utf-8") as f:
        f.write(msg + "\n")

# ---------- Configuração do logging ----------
class FileLogger(logging.StreamHandler):
    def emit(self, record):
        log_entry = self.format(record)
        salvar_log(log_entry)   # grava no arquivo
        sys.__stdout__.write(log_entry + "\n")  # continua mostrando no terminal

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[FileLogger()]
)
logger = logging.getLogger(__name__)

# ---------- Captura global de exceções ----------
def excecao_global(exc_type, exc_value, exc_traceback):
    """Captura qualquer erro não tratado e salva no bot.log"""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    erro = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    salvar_log("EXCEÇÃO NÃO TRATADA:\n" + erro)

sys.excepthook = excecao_global

# ---------- Carregar questões ----------
with open("quizzes.json", "r", encoding="utf-8") as f:
    QUESTOES = json.load(f)

# ---------- Função utilitária ----------
async def enviar_quiz_para_chat(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Envia um quiz para o chat_id informado"""
    questao = random.choice(QUESTOES)

    poll_message = await context.bot.send_poll(
        chat_id=chat_id,
        question=questao["pergunta"],
        options=questao["opcoes"],
        type=Poll.QUIZ,
        correct_option_id=questao["correta"],
        is_anonymous=False
    )

    context.bot_data[poll_message.poll.id] = {
        "quiz_id": questao["id"],
        "correta": questao["correta"],
        "pontos": 1,
        "chat_id": chat_id
    }

# ---------- Comando /quiz ----------
async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await enviar_quiz_para_chat(context, update.message.chat_id)

# ---------- Main ----------
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("quiz", quiz))

    jogadores.registrar_handlers(app)
    pontos.registrar_handlers(app)
    ranking.registrar_handlers(app)
    logs.registrar_handlers(app)
    link_log.registrar_handlers(app)
    broadcast.registrar_handlers(app)
    ia_quiz.registrar_handlers(app)
    timer_post.registrar_handlers(app)   # 👈 Novo handler registrado

    salvar_log("Bot rodando 🚀")
    print("Bot rodando 🚀")
    app.run_polling()

if __name__ == "__main__":
    main()