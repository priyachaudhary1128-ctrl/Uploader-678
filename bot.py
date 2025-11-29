import os
import zipfile
import pyAesCrypt
from telebot import TeleBot
from telebot.types import Message

BOT_TOKEN = "8252945981:AAHwlBW-CbZgXaU8s-dZoBlddivdt-WcnB8"

bot = TeleBot(BOT_TOKEN)

# ==========================
# Detect DRM (dummy check)
# ==========================
def is_drm_file(file_path):
    # Common DRM signatures
    drm_extensions = [".drm", ".lcp", ".acsm"]
    drm_keywords = ["DRM", "Encrypted", "Protected"]

    ext = os.path.splitext(file_path)[1].lower()

    if ext in drm_extensions:
        return True

    try:
        with open(file_path, "rb") as f:
            data = f.read(1024).decode(errors="ignore")
            if any(k in data for k in drm_keywords):
                return True
    except:
        pass

    return False


# ==========================
# Detect Encrypted ZIP File
# ==========================
def is_encrypted_zip(file_path):
    try:
        with zipfile.ZipFile(file_path) as z:
            if z.testzip() is not None:
                return True
            for zinfo in z.infolist():
                if zinfo.flag_bits & 0x1:
                    return True
        return False
    except:
        return False


# ==========================
# Handle ZIP / Unzip
# ==========================
def unzip_file(file_path, output_folder):
    with zipfile.ZipFile(file_path, "r") as z:
        z.extractall(output_folder)


# ==========================
# MAIN BOT HANDLER
# ==========================
@bot.message_handler(content_types=['document'])
def handle_docs(message: Message):
    file_info = bot.get_file(message.document.file_id)
    downloaded_file = bot.download_file(file_info.file_path)

    file_name = message.document.file_name
    file_path = f"downloads/{file_name}"

    os.makedirs("downloads", exist_ok=True)
    os.makedirs("unzipped", exist_ok=True)

    # Save File
    with open(file_path, "wb") as f:
        f.write(downloaded_file)

    # 1. DRM Detection
    if is_drm_file(file_path):
        bot.reply_to(message, "❌ **DRM Protected File Detected**\nIs file ko open/modify nahi kiya ja sakta.")
        return

    # 2. Encrypted ZIP
    if file_name.endswith(".zip") and is_encrypted_zip(file_path):
        bot.reply_to(message, "🔐 **Encrypted ZIP detected**\nPlease send the password.")
        return

    # 3. Normal ZIP
    if file_name.endswith(".zip"):
        try:
            unzip_path = f"unzipped/{file_name}_folder"
            unzip_file(file_path, unzip_path)
            bot.reply_to(message, f"✅ Normal ZIP Unzipped Successfully!\nFolder: {unzip_path}")
        except:
            bot.reply_to(message, "❌ Error unzipping ZIP file.")
        return

    # 4. Non-DRM Normal File
    bot.reply_to(message, "✅ **Non-DRM File Detected**\nFile is Safe & Normal.")


bot.infinity_polling()
