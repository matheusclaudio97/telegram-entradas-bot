from telegram import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ================== CONFIGURAÇÕES ==================

TOKEN = "8594664856:AAFNCAl54Z0wToFykT4AaQ3smyIbhZItmFg"
AFFILIATE_LINK = "https://media1.stakeaffiliates-br.com/redirect.aspx?pid=13393&bid=1484"  # link da casa X
GROUP_LINK = "https://t.me/+SQJAtOL5XvU3NWEx"       # link de convite do grupo
ADMIN_CHAT_ID = 861712159                        # seu ID no Telegram (número)

# Guarda estado simples em memória
user_states = {}      # {user_id: "aguardando_identificador" | "aprovado" | ...}
user_identifiers = {} # {user_id: "email ou username informado"}

# ================== HANDLERS ==================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler do /start com parâmetro"""
    user = update.effective_user
    args = context.args

    # Se veio com parâmetro /start entradas_gratis
    if args and args[0] == "entradas_gratis":
        welcome_text = (
            "👋 *Bem-vindo(a) ao Canal Matheus Claudio - NBA de ENTRADAS GRÁTIS!*\n\n"
            "Aqui eu compartilho *entradas filtradas* que eu mesmo uso, com foco em longo prazo e gestão de banca.\n\n"
            "✅ Para ter acesso ao *grupo exclusivo de entradas grátis*, você precisa:\n"
            "1️⃣ Se cadastrar na casa de apostas *STAKE* pelo meu link oficial\n"
            "2️⃣ Fazer *pelo menos 1 depósito de R$20*\n\n"
            f"🔗 *Link oficial da casa STAKE:*\n👉 [CLIQUE AQUI PARA SE CADASTRAR]({AFFILIATE_LINK})\n\n"
            "Depois que fizer o cadastro + depósito, clique no botão abaixo:"
        )

        keyboard = [
            [
                InlineKeyboardButton(
                    "✅ Já me cadastrei e depositei", callback_data="ja_cadastrei"
                )
            ]
        ]

        await update.message.reply_text(
            welcome_text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
            disable_web_page_preview=True,
        )
    else:
        await update.message.reply_text(
            "Olá! 👋\n\nUse o link correto para entrar no Canal do Matheus Claudio - NBA de entradas grátis:\n"
            "👉 https://t.me/MatheusClaudioNBABot?start=entradas_gratis"
        )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler dos botões (callback_data)"""
    query = update.callback_query
    await query.answer()  # responde o callback

    user = query.from_user
    user_id = user.id

    if query.data == "ja_cadastrei":
        # Marca estado do usuário
        user_states[user_id] = "aguardando_identificador"

        text = (
            "🔎 *Perfeito!*\n\n"
            "Agora me manda aqui *o e-mail ou usuário* que você usou para se cadastrar na STAKE.\n\n"
            "Eu vou conferir no sistema se você:\n"
            "• se cadastrou pelo *meu link* ✅\n"
            "• fez *pelo menos 1 depósito de R$20* ✅\n\n"
            "Assim que eu confirmar, você recebe o link do *grupo de entradas grátis* aqui mesmo no bot."
        )
        await query.message.reply_text(text, parse_mode="Markdown")


async def coletar_dados(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Coleta e-mail/username do usuário quando está no estado certo"""
    user = update.effective_user
    user_id = user.id
    text = update.message.text

    # Só trata se ele estiver no estado de aguardar identificador
    if user_states.get(user_id) == "aguardando_identificador":
        user_identifiers[user_id] = text

        # Confirma pro usuário
        await update.message.reply_text(
            "✅ Perfeito! Vou verificar seu cadastro e depósito.\n\n"
            "Assim que eu confirmar, você recebe aqui o link do grupo de entradas grátis. "
            "Normalmente isso leva poucos minutos (quando estou online)."
        )

        # Notifica o admin
        admin_msg = (
            "👤 *Novo pedido de acesso ao grupo de entradas grátis*\n\n"
            f"• Nome: {user.full_name}\n"
            f"• Username: @{user.username if user.username else 'sem username'}\n"
            f"• ID: `{user_id}`\n"
            f"• Identificador (e-mail/usuário na STAKE): `{text}`\n\n"
            f"Para aprovar após conferir no painel, use:\n"
            f"`/aprovar {user_id}`"
        )

        await context.bot.send_message(
            chat_id=ADMIN_CHAT_ID,
            text=admin_msg,
            parse_mode="Markdown",
        )

    else:
        await update.message.reply_text(
            "Se você quer acesso ao grupo de *entradas grátis*, use o link:\n"
            "👉 https://t.me/MatheusClaudioNBABot?start=entradas_gratis"
        )


async def aprovar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando para o ADMIN aprovar algum usuário e mandar o link do grupo"""
    user = update.effective_user

    if user.id != ADMIN_CHAT_ID:
        await update.message.reply_text("❌ Você não tem permissão para usar esse comando.")
        return

    if not context.args:
        await update.message.reply_text("Use: /aprovar <user_id>")
        return

    try:
        target_user_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID inválido. Use um número, ex: /aprovar 123456789")
        return

    # Marca como aprovado
    user_states[target_user_id] = "aprovado"

    # Envia mensagem para o usuário aprovado
    try:
        msg_user = (
            "✅ *Cadastro confirmado!*\n\n"
            "Acabei de validar seu cadastro + depósito de R$20 na casa STAKE.\n\n"
            "Aqui está o link do nosso *grupo de ENTRADAS GRÁTIS*:\n"
            f"👉 {GROUP_LINK}\n\n"
            "📌 *Dicas importantes:*\n"
            "• Ative as notificações do grupo\n"
            "• Leia a mensagem fixada\n"
            "• Aposte sempre com gestão de banca e responsabilidade (proibido para menores de 18 anos)."
        )

        await context.bot.send_message(
            chat_id=target_user_id,
            text=msg_user,
            parse_mode="Markdown",
            disable_web_page_preview=True,
        )

        await update.message.reply_text(f"✅ Usuário {target_user_id} aprovado e link enviado.")
    except Exception as e:
        await update.message.reply_text(
            f"⚠️ Não consegui enviar mensagem para o usuário {target_user_id}. "
            f"Ele precisa ter falado com o bot pelo menos uma vez. Erro: {e}"
        )


# ================== MAIN ==================

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(CommandHandler("aprovar", aprovar))

    # Coleta texto do usuário (para pegar e-mail/username)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, coletar_dados))

    app.run_polling()
