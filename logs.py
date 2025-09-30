import logging
import sys
import traceback
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

LOG_FILE = "bot.log"


# ---------- Função para salvar logs ----------
def salvar_log(msg: str):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


# ---------- Logger customizado ----------
class FileLogger(logging.StreamHandler):
    def emit(self, record):
        log_entry = self.format(record)
        salvar_log(log_entry)   # grava no arquivo
        sys.__stdout__.write(log_entry + "\n")  # ainda mostra no terminal


# ---------- Configuração de logging ----------
def configurar_logs():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[FileLogger()]
    )


# ---------- Captura de exceções ----------
def excecao_global(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    erro = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    salvar_log("EXCEÇÃO NÃO TRATADA:\n" + erro)


# ---------- Comando /log ----------
async def mostrar_logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            conteudo = f.read()[-4000:]  # 🔹 manda só os últimos 4000 chars (limite do Telegram)
    except FileNotFoundError:
        conteudo = "⚠️ Nenhum log encontrado ainda."

    await update.message.reply_text(
        f"📜 Últimos registros do log:\n\n{conteudo}"
    )


# ---------- Registrar handlers ----------
def registrar_handlers(app):
    sys.excepthook = excecao_global
    configurar_logs()
    app.add_handler(CommandHandler("log", mostrar_logs))