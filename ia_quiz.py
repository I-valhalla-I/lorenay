import os
import json
import logging
import random
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

logger = logging.getLogger(__name__)

QUIZ_FILE = "quizzes.json"

# --- Funções utilitárias ---
def carregar_quizzes():
    if not os.path.exists(QUIZ_FILE):
        return []
    with open(QUIZ_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar_quizzes(quizzes):
    with open(QUIZ_FILE, "w", encoding="utf-8") as f:
        json.dump(quizzes, f, ensure_ascii=False, indent=2)

def gerar_id_unico():
    quizzes = carregar_quizzes()
    if not quizzes:
        return 1
    return max(q["id"] for q in quizzes) + 1

# --- Aqui seria sua função de IA ---
async def gerar_quiz_com_ia(tema: str | None = None):
    # Simulação de geração via IA (substituir pela chamada real)
    perguntas = [
        {"pergunta": f"Pergunta sobre {tema or 'tema livre'} {i+1}?",
         "opcoes": ["A", "B", "C", "D"],
         "correta": random.choice(["A", "B", "C", "D"])}
        for i in range(3)
    ]
    return {
        "id": gerar_id_unico(),
        "tema": tema or "livre",
        "perguntas": perguntas
    }

# --- Handler principal ---
async def gerar_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE, tema: str | None = None):
    # pega tema da /gerarquiz se veio argumento
    if not tema and context.args:
        tema = " ".join(context.args)

    # 🔧 Correção aqui: só responde se tiver mensagem
    if update and update.message:
        await update.message.reply_text(f"🤖 Gerando quiz com a IA... (tema: {tema or 'livre'})")
    else:
        logger.info(f"🤖 Gerando quiz automático com a IA... (tema: {tema or 'livre'})")

    # gera quiz
    quiz = await gerar_quiz_com_ia(tema)

    # salva no banco
    quizzes = carregar_quizzes()
    quizzes.append(quiz)
    salvar_quizzes(quizzes)

    if update and update.message:
        await update.message.reply_text(f"✅ Quiz gerado e salvo com sucesso! (id: {quiz['id']})")
    else:
        logger.info(f"✅ Quiz gerado e salvo automaticamente! (id: {quiz['id']})")

    return quiz  # 👈 importante: o timer_post precisa receber esse objeto

# --- Comando Telegram ---
def registrar_handlers(app):
    app.add_handler(CommandHandler("gerarquiz", gerar_quiz))