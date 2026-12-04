
import base64
import io
import json
import logging
import subprocess
import sys
import urllib.request
import urllib.error

try:
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import (
        Application,
        CommandHandler,
        CallbackQueryHandler,
        MessageHandler,
        ContextTypes,
        filters,
    )
except ImportError:
    print("Installing python-telegram-bot...")
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "python-telegram-bot"])
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import (
        Application,
        CommandHandler,
        CallbackQueryHandler,
        MessageHandler,
        ContextTypes,
        filters,
    )

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
log = logging.getLogger(__name__)

BOT_TOKEN = "التوكن هنا"
API_BASE = "https://waledpro.com/api/tunnel"
API_KEY = "by-telegram@waledpro"
CHANNEL = "https://t.me/waledpro"

APPS = [
    ("mnr", "MNR TUNNEL PLUS"),
    ("abo", "AboWaged VPN"),
    ("hamo", "Hamo Tunnel Plus"),
    ("hat", "HA Tunnel Plus (.hat)"),
    ("apna", "APNA Tunnel Lite"),
    ("mx", "Mx Tunnel PRO"),
    ("mtm", "MTM Tunnel Lite"),
    ("fx", "Fx Tunnel"),
    ("trm", "TRM Tunnel"),
    ("tss", "TSS Tunnel"),
    ("oc", "Open Custom"),
    ("wolf", "Wolf Custom VPN"),
]


def api_call(path, payload, timeout=180):
    req = urllib.request.Request(
        API_BASE + path,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json",
                 "x-app-version": "1.9.7",
                 "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                               "AppleWebKit/537.36 (KHTML, like Gecko) "
                               "Chrome/126.0 Safari/537.36"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def main_kb():
    rows = [[InlineKeyboardButton("🔓 " + title, callback_data="tun_" + key)]
            for key, title in APPS]
    rows.append([InlineKeyboardButton("📢 قناتنا", url=CHANNEL)])
    return InlineKeyboardMarkup(rows)


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🧩 <b>بوت فك تطبيقات التانل</b>\n\nاختر التطبيق:",
        reply_markup=main_kb(), parse_mode="HTML")


async def menu(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if q.data == "tun_menu":
        await q.answer()
        await q.message.edit_text("🧩 <b>اختر التطبيق:</b>",
                                  reply_markup=main_kb(), parse_mode="HTML")


async def app_cb(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if not q.data.startswith("tun_"):
        return
    key = q.data[4:]
    if key == "menu":
        return
    title = dict(APPS).get(key, key)
    await q.answer()
    if key == "hat":
        ctx.user_data["wait_hat"] = True
        await q.message.edit_text(
            "🧵 <b>HA Tunnel Plus</b>\n\nابعت ملف الـ <code>.hat</code> وسوف أبدأ الفك فوراً.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="tun_menu")]]),
            parse_mode="HTML")
        return
    msg = await q.message.edit_text("⏳ جاري الفك على السيرفر: <b>%s</b>..." % title,
                                    parse_mode="HTML")
    try:
        payload = api_call("/decrypt", {"key": API_KEY, "app": key})
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "unknown"))
        data = payload["data"]
        await q.message.reply_document(
            document=io.BytesIO(base64.b64decode(data["zip"])),
            filename="%s.zip" % data.get("name", key),
            caption="✅ <b>%s مفكوك بنجاح!</b>\n📌 الإصدار: <code>%s</code>\n\n📢 @waledpro" % (
                title, data.get("version", "?")),
            parse_mode="HTML",
            reply_markup=main_kb())
        await msg.delete()
    except Exception as e:
        log.error("decrypt %s failed: %s", key, e)
        await msg.edit_text("❌ فشل الفك: %s" % str(e)[:150],
                            reply_markup=main_kb())


async def hat_file(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.user_data.get("wait_hat"):
        return
    ctx.user_data["wait_hat"] = False
    doc = update.message.document
    msg = await update.message.reply_text("🔓 تم استلام الملف... جاري الفك ⏳")
    try:
        f = await doc.get_file()
        raw = bytes(await f.download_as_bytearray())
        payload = api_call("/decrypt_hat",
                           {"key": API_KEY,
                            "file": base64.b64encode(raw).decode()})
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "unknown"))
        data = payload["data"]
        await update.message.reply_document(
            document=io.BytesIO(base64.b64decode(data["zip"])),
            filename="HA_Tunnel_Plus_hat.zip",
            caption="✅ <b>تم فك ملف HA Tunnel Plus بنجاح!</b>\n\n📢 @waledpro",
            parse_mode="HTML",
            reply_markup=main_kb())
        await msg.delete()
    except Exception as e:
        log.error("hat failed: %s", e)
        await msg.edit_text("❌ فشل الفك: %s" % str(e)[:150],
                            reply_markup=main_kb())


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(menu, pattern="^tun_menu$"))
    app.add_handler(CallbackQueryHandler(app_cb, pattern="^tun_"))
    app.add_handler(MessageHandler(filters.Document.ALL, hat_file))
    log.info("tunnel bot starting")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
