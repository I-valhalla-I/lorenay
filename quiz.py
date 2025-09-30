import random
import json
from telegram import Poll, Update
from telegram.ext import ContextTypes

# Carregar questões do arquivo JSON
with open("quizzes.json", "r", encoding="utf-8") as f:
    QUESTOES = json.load(f)


async def enviar_quiz_para_chat(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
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
        "chat_id": chat_id  # 👈 grava grupo correto
    }


# Handler normal do /quiz
async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await enviar_quiz_para_chat(context, update.message.chat_id)


def registrar_handlers(app):
    from telegram.ext import CommandHandler
    app.add_handler(CommandHandler("quiz", quiz))