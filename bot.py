import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "1632980346"))

def descargar_archivo(url):
    nombre = url.split("/")[-1].split("?")[0] or "archivo_descargado"
    r = requests.get(url, stream=True)
    with open(nombre, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024):
            if chunk:
                f.write(chunk)
    return nombre

async def manejar_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID:
        await update.message.reply_text("❌ No tienes permiso para usar este bot.")
        return

    texto = update.message.text.strip()
    if texto.startswith("http://") or texto.startswith("https://"):
        await update.message.reply_text("⬇️ Descargando archivo, espera un momento...")
        try:
            archivo = descargar_archivo(texto)
            with open(archivo, "rb") as f:
                await context.bot.send_document(chat_id=user_id, document=f)
            os.remove(archivo)
        except Exception as e:
            await update.message.reply_text(f"⚠️ Error: {e}")
    else:
        await update.message.reply_text("Envíame un enlace directo para descargar el archivo.")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, manejar_mensaje))
    print("✅ Bot ejecutándose en Render...")
    app.run_polling()