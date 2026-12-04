import subprocess
import sys
import importlib


def ensure_package(pip_name, import_name=None):
    import_name = import_name or pip_name
    try:
        importlib.import_module(import_name)
        return True
    except ImportError:
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", pip_name]
            )
            importlib.invalidate_caches()
            importlib.import_module(import_name)
            return True
        except Exception:
            return False


ensure_package("pycryptodome", "Crypto")
ensure_package("python-telegram-bot", "telegram")


import base64
import binascii
import os
import logging

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from Crypto.Cipher import AES


BOT_TOKEN = os.environ.get("BOT_TOKEN", "التوكن هنا")

HIDDEN_KEY = "<n3t5yn4^n3tm0d>"

KEYS = [
    HIDDEN_KEY,
    "_netsyna_netmod_",
    "nicetrybuddygoon",
]

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


def aes_ecb_decrypt(ct, key):
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.decrypt(ct)


def pkcs7_unpad(data, bs=16):
    if not data or len(data) % bs != 0:
        raise ValueError("bad length for unpad")
    pad = data[-1]
    if pad < 1 or pad > bs:
        raise ValueError("bad padding len %d" % pad)
    if data[-pad:] != bytes([pad]) * pad:
        raise ValueError("bad padding bytes")
    return data[:-pad]


def clean_b64(s):
    return "".join(s.split())


def decrypt_blob(b64text, keys=None):
    raw = clean_b64(b64text)
    raw += "=" * (-len(raw) % 4)
    try:
        ct = base64.b64decode(raw)
    except (binascii.Error, ValueError) as e:
        raise ValueError("base64 decode failed: %s" % e)
    last = None
    for k in (keys or KEYS):
        kb = k.encode("utf-8")
        if len(kb) not in (16, 24, 32):
            continue
        try:
            pt = aes_ecb_decrypt(ct, kb)
            return pkcs7_unpad(pt), k
        except Exception as e:
            last = e
            continue
    raise ValueError("no key matched (%s)" % last)


def decrypt_link(link, keys=None):
    link = link.strip()
    proto, payload = None, link
    if "://" in link:
        scheme, rest = link.split("://", 1)
        if scheme.startswith("nm-"):
            proto = scheme[3:]
            payload = rest
        elif scheme.startswith("nm"):
            proto = scheme[2:].lstrip("-")
            payload = rest
    pt, key = decrypt_blob(payload, keys)
    text = pt.decode("utf-8", "replace").replace("\x00", "")
    if proto:
        text = proto + "://" + text
    return text, key


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ابعت الرابط أو الملف")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text:
        return

    tokens = text.replace("\n", " ").split()
    links = [
        t.strip("\"'`,;")
        for t in tokens
        if t.startswith("nm-") and "://" in t
    ]

    if not links:
        if len(text) > 20 and all(c.isalnum() or c in "+/=\n\r " for c in text):
            try:
                pt, key = decrypt_blob(text, KEYS)
                out = pt.decode("utf-8", "replace").replace("\x00", "")
                await update.message.reply_text(
                    f"```\n{out}\n```",
                    parse_mode="Markdown",
                )
                return
            except Exception as e:
                await update.message.reply_text(f"فشل: {e}")
                return
        await update.message.reply_text("ابعت رابط nm-")
        return

    results = []
    for lk in links:
        try:
            dec, key = decrypt_link(lk, KEYS)
            results.append(f"```\n{dec}\n```")
        except Exception as e:
            results.append(f"فشل: {e}")

    await update.message.reply_text("\n\n".join(results), parse_mode="Markdown")


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    if not doc:
        return
    try:
        tg_file = await doc.get_file()
        data = await tg_file.download_as_bytearray()
        content = bytes(data).decode("utf-8", "replace")

        tokens = content.replace("\n", " ").split()
        links = [
            t.strip("\"'`,;")
            for t in tokens
            if t.startswith("nm-") and "://" in t
        ]

        if not links:
            try:
                pt, key = decrypt_blob(content, KEYS)
                out = pt.decode("utf-8", "replace").replace("\x00", "")
                await update.message.reply_text(
                    f"```\n{out}\n```",
                    parse_mode="Markdown",
                )
            except Exception as e:
                await update.message.reply_text(f"فشل: {e}")
            return

        results = []
        for lk in links:
            try:
                dec, key = decrypt_link(lk, KEYS)
                results.append(f"```\n{dec}\n```")
            except Exception as e:
                results.append(f"فشل: {e}")

        await update.message.reply_text("\n\n".join(results), parse_mode="Markdown")

    except Exception as e:
        await update.message.reply_text(f"فشل: {e}")


def main():
    if not BOT_TOKEN:
        print("BOT_TOKEN missing")
        return

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling()


if __name__ == "__main__":
    main()
    
    
    #by waledpro
    #by telegram @waledpro