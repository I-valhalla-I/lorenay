import logging
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

import jogadores
import quiz  # usa quiz.enviar_quiz_para_chat

logger = logging.getLogger(__name__)
ADMINS = [635986584, 8126443922]  # coloca aqui os IDs dos admins que podem usar /broadcast


def admin_autorizado(user_id: int) -> bool:
    return user_id in ADMINS


async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not admin_autorizado(user.id):
        await update.message.reply_text("⚠️ Você não tem permissão para usar este comando.")
        return

    args = context.args or []
    dry_run = len(args) > 0 and args[0].lower() in ("test", "dry", "preview")

    dados = jogadores.carregar_jogadores()
    if not dados:
        await update.message.reply_text("⚠️ Nenhum grupo ou jogador registrado ainda.")
        return

    # Coleta chat_id válidos a partir de várias possíveis chaves usadas no players.json
    chats = set()
    for player_id, player_data in dados.items():
        # possíveis nomes de campo que você pode ter usado
        for key in ("grupo_id", "chat_id", "grupo", "chat"):
            if key in player_data:
                val = player_data.get(key)
                if val is None:
                    break
                # converte string pra int quando necessário
                try:
                    chat_int = int(val)
                    chats.add(chat_int)
                except Exception:
                    logger.warning(f"chat_id inválido para player {player_id}: {val}")
                break  # achou uma chave válida para esse jogador -> próximo jogador

    if not chats:
        # mostra amostra dos players para ajudar debugging
        sample = list(dados.items())[:6]
        exemplo_txt = "\n".join(f"- {pid}: {pdata}" for pid, pdata in sample)
        await update.message.reply_text(
            "⚠️ Não foram encontrados chat_id válidos no players.json.\n"
            "Verifique se os jogadores foram registrados com `/join` no grupo correto.\n\n"
            f"Exemplos do arquivo (amostra):\n{exemplo_txt}"
        )
        return

    chats_list = sorted(chats)

    # Dry-run: apenas informa o que seria enviado
    if dry_run:
        await update.message.reply_text(
            f"🔎 Dry-run: {len(dados)} players carregados, {len(chats_list)} chats únicos encontrados.\n"
            f"Exemplo (até 10): {chats_list[:10]}"
        )
        return

    await update.message.reply_text(f"🚀 Iniciando broadcast para {len(chats_list)} chats...")

    enviados = 0
    falhas = []

    for chat_id in chats_list:
        try:
            await quiz.enviar_quiz_para_chat(context, chat_id)
            enviados += 1
        except Exception as e:
            logger.exception(f"Erro ao enviar quiz para chat {chat_id}")
            falhas.append(chat_id)

    resumo = (
        f"✅ Broadcast concluído!\n\n"
        f"📤 Enviados: {enviados}\n"
        f"❌ Falhas: {len(falhas)}"
    )
    if falhas:
        resumo += "\nChats com falha (até 20): " + ", ".join(str(c) for c in falhas[:20])

    await update.message.reply_text(resumo)


def registrar_handlers(app):
    app.add_handler(CommandHandler("broadcast", broadcast))