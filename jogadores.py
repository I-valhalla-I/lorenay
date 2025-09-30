import json
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes
from level import progress_bar   # ⬅️ importa a barra do módulo novo

DB_FILE = "players.json"


def carregar_jogadores():
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def salvar_jogadores(dados):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)


# ⚠️ Mantive a antiga, caso tu use em outros lugares ainda
def barra_progresso(pontos, meta=10):
    total_blocos = meta
    preenchidos = min(pontos, meta)
    barra = "█" * preenchidos + "░" * (total_blocos - preenchidos)
    return f"( {barra} ) {pontos}/{meta} pontos"


async def safe_reply(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
    """Tenta responder via reply_text, se não der usa send_message."""
    if update.message:
        await update.message.reply_text(text)
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text=text)


async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    dados = carregar_jogadores()

    if str(user.id) not in dados:
        dados[str(user.id)] = {
            "nome": user.first_name,
            "pontos": 0,
            "chat_id": update.effective_chat.id  # 👈 mais seguro que usar message.chat_id
        }
        salvar_jogadores(dados)
        await safe_reply(update, context, f"✅ Jogador(a){user.first_name} entrou no jogo!")
    else:
        await safe_reply(update, context, "⚠️ Você já está registrado(a)!")


async def score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    dados = carregar_jogadores()

    if str(user.id) in dados:
        pontos = dados[str(user.id)]["pontos"]
        barra = progress_bar(pontos)  # ⬅️ usa a barra de níveis
        await safe_reply(
            update,
            context,
            f"📊 {user.first_name}, você tem {pontos} ponto(s).\n{barra}"
        )
    else:
        await safe_reply(update, context, "⚠️ Você ainda não está no jogo. Use /join.")


def registrar_handlers(app):
    app.add_handler(CommandHandler("join", join))
    app.add_handler(CommandHandler("score", score))