import json
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from level import progress_bar, get_level  # ⬅️ usa level.py

DB_FILE = "players.json"


def carregar_jogadores():
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


async def ranking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    dados = carregar_jogadores()

    if not dados:
        await update.message.reply_text("⚠️ Nenhum jogador registrado ainda.")
        return

    # ordena pelo maior número de pontos
    jogadores_ordenados = sorted(
        dados.items(), key=lambda x: x[1]["pontos"], reverse=True
    )

    top = jogadores_ordenados[:10]  # top 10 jogadores

    medalhas = ["🥇", "🥈", "🥉"]  # top 3
    mensagem = "🏆 *Ranking dos Jogadores*\n\n"

    for pos, (user_id, info) in enumerate(top, start=1):
        pontos = info["pontos"]
        level = get_level(pontos)
        barra = progress_bar(pontos, length=5)  # barra menor pro ranking

        prefixo = medalhas[pos - 1] if pos <= 3 else f"{pos}."
        mensagem += (
            f"{prefixo} {info['nome']} — {pontos} pts (Lvl {level})\n{barra}\n\n"
        )

    # 🔎 mostrar posição do jogador que chamou
    user = update.effective_user
    if str(user.id) in dados:
        jogador = dados[str(user.id)]
        pontos = jogador["pontos"]
        level = get_level(pontos)

        # descobrir posição real no ranking completo
        posicao = next(
            (i for i, (uid, _) in enumerate(jogadores_ordenados, start=1) if uid == str(user.id)),
            None,
        )

        if posicao:
            mensagem += (
                f"➡️ Você está na *posição {posicao}* com {pontos} ponto(s) (Lvl {level})."
            )

    await update.message.reply_text(mensagem, parse_mode="Markdown")


def registrar_handlers(app):
    app.add_handler(CommandHandler("ranking", ranking))