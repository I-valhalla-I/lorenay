import json
import logging
from telegram import Update
from telegram.ext import PollAnswerHandler, ContextTypes

import jogadores
import warning  # 👈 importa o warning.py
from level import progress_bar  # ⬅️ importa a barra de níveis

DB_FILE = "players.json"
logger = logging.getLogger(__name__)

# 🔹 Dicionário global: guarda a última mensagem enviada em cada chat
ULTIMA_MSG_FEEDBACK = {}


def carregar_jogadores():
    return jogadores.carregar_jogadores()


def salvar_jogadores(dados):
    jogadores.salvar_jogadores(dados)


async def receber_resposta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    resposta = update.poll_answer
    user_id = resposta.user.id
    opcoes = resposta.option_ids

    if not opcoes:
        return

    resposta_usuario = opcoes[0]

    quiz_info = context.bot_data.get(resposta.poll_id)
    if not quiz_info:
        return

    correta = quiz_info["correta"]
    pontos_quiz = quiz_info["pontos"]

    dados = carregar_jogadores()

    if str(user_id) not in dados:
        # 👇 chama o warning quando o jogador não existe
        await warning.verificar_jogador(update, context)
        return

    jogador = dados[str(user_id)]

    if resposta_usuario == correta:
        jogador["pontos"] += pontos_quiz
        salvar_jogadores(dados)

        barra = progress_bar(jogador["pontos"])  # ⬅️ agora usa level.py

        # 🔹 envia mensagem para o chat registrado do jogador (grupo ou PV)
        chat_id_destino = jogador.get("chat_id", resposta.user.id)

        # 🔸 Se já existe uma última mensagem no chat, apaga
        if chat_id_destino in ULTIMA_MSG_FEEDBACK:
            try:
                await context.bot.delete_message(
                    chat_id=chat_id_destino,
                    message_id=ULTIMA_MSG_FEEDBACK[chat_id_destino]
                )
            except Exception:
                pass  # ignora erro caso já tenha sido apagada

        # 🔸 Envia a nova mensagem
        msg = await context.bot.send_message(
            chat_id=chat_id_destino,
            text=(
                f"✅ Parabéns {jogador['nome']}, você acertou e ganhou {pontos_quiz} ponto(s)!\n\n"
                f"📊 Status atual:\n{barra}"
            )
        )

        # 🔸 Atualiza o ID da última mensagem
        ULTIMA_MSG_FEEDBACK[chat_id_destino] = msg.message_id

    else:
        # não notifica erro pra não dar spoiler
        pass


def registrar_handlers(app):
    app.add_handler(PollAnswerHandler(receber_resposta))