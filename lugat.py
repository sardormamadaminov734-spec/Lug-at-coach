from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

TOKEN = "9093113087:AAHWqT_jTo4g-W3I5ZxjGIvP2AUeWBJYz_0"

SOZLAR = [
    {
        "soz": "achieve",
        "tarjima": "erishmoq",
        "misol": "I want to achieve my goals.",
        "variantlar": ["erishmoq", "qochmoq", "tanlamoq", "unutmoq"],
    },
    {
        "soz": "decide",
        "tarjima": "qaror qilmoq",
        "misol": "We need to decide today.",
        "variantlar": ["qaror qilmoq", "yugurmoq", "kutmoq", "o‘qimoq"],
    },
    {
        "soz": "improve",
        "tarjima": "yaxshilamoq",
        "misol": "Practice helps improve English.",
        "variantlar": ["yaxshilamoq", "yopmoq", "sotmoq", "boshlamoq"],
    },
    {
        "soz": "require",
        "tarjima": "talab qilmoq",
        "misol": "This task requires patience.",
        "variantlar": ["talab qilmoq", "saqlamoq", "izlamoq", "chizmoq"],
    },
    {
        "soz": "support",
        "tarjima": "qo‘llab-quvvatlamoq",
        "misol": "Friends support each other.",
        "variantlar": ["qo‘llab-quvvatlamoq", "to‘xtatmoq", "almashtirmoq", "ko‘rmoq"],
    },
]

# foydalanuvchi holati: user_id -> {"idx": 0, "lugat": set(), "mashq_idx": 0, "togri_soni": 0}
HOLAT = {}

def foydalanuvchi_ol(uid: int) -> dict:
    if uid not in HOLAT:
        HOLAT[uid] = {
            "idx": 0,
            "lugat": set(),
            "mashq_idx": 0,
            "togri_soni": 0,
        }
    return HOLAT[uid]

def soz_matni(idx: int) -> str:
    s = SOZLAR[idx]
    return (
        f"Bugungi {idx + 1}-so‘z: {s['soz']}\n"
        f"Tarjimasi: {s['tarjima']}\n"
        f"Misol: {s['misol']}"
    )

def soz_klaviaturasi(idx: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Saqlash", callback_data=f"save_{idx}"),
            InlineKeyboardButton("Keyingisi", callback_data=f"next_{idx}"),
        ]
    ])

def mashq_klaviaturasi(m_idx: int, variantlar: list[str]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(variantlar[0], callback_data=f"m_{m_idx}_0"),
            InlineKeyboardButton(variantlar[1], callback_data=f"m_{m_idx}_1"),
        ],
        [
            InlineKeyboardButton(variantlar[2], callback_data=f"m_{m_idx}_2"),
            InlineKeyboardButton(variantlar[3], callback_data=f"m_{m_idx}_3"),
        ],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Lug‘at murabbiyi botiga xush kelibsiz!\n"
        "Buyruqlar: /bugun, /mashq, /lugatim, /daraja"
    )

async def bugun(update: Update, context: ContextTypes.DEFAULT_TYPE):
    h = foydalanuvchi_ol(update.effective_user.id)
    idx = h["idx"] % len(SOZLAR)
    h["idx"] = idx
    await update.message.reply_text(soz_matni(idx), reply_markup=soz_klaviaturasi(idx))

async def soz_tugmalari(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    h = foydalanuvchi_ol(query.from_user.id)

    amal, idx_str = query.data.split("_")
    idx = int(idx_str)

    if amal == "save":
        soz = SOZLAR[idx]["soz"]
        h["lugat"].add(soz)
        await query.answer(f"«{soz}» lug‘atga saqlandi!", show_alert=False)
    elif amal == "next":
        yangi_idx = (idx + 1) % len(SOZLAR)
        h["idx"] = yangi_idx
        await query.edit_message_text(
            soz_matni(yangi_idx),
            reply_markup=soz_klaviaturasi(yangi_idx),
        )

async def mashq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    h = foydalanuvchi_ol(update.effective_user.id)
    h["mashq_idx"] = 0
    h["togri_soni"] = 0
    s = SOZLAR[0]
    await update.message.reply_text(
        f"«{s['soz']}» so‘zining tarjimasi?",
        reply_markup=mashq_klaviaturasi(0, s["variantlar"]),
    )

async def mashq_javob(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    h = foydalanuvchi_ol(query.from_user.id)

    _, m_idx_str, var_str = query.data.split("_")
    m_idx = int(m_idx_str)
    var_idx = int(var_str)

    if m_idx != h["mashq_idx"]:
        await query.answer("Bu eski savol tugmasi.", show_alert=False)
        return

    s = SOZLAR[m_idx]
    tanlangan = s["variantlar"][var_idx]
    jami_soni = len(SOZLAR)

    if tanlangan == s["tarjima"]:
        h["togri_soni"] += 1
        javob_matn = f"To‘g‘ri! {h['togri_soni']} / {jami_soni}"
    else:
        javob_matn = f"Xato! To‘g‘ri javob: {s['tarjima']} ({h['togri_soni']} / {jami_soni})"

    await query.edit_message_text(f"«{s['soz']}» — {tanlangan}\n{javob_matn}")

    keyingi = m_idx + 1
    if keyingi < jami_soni:
        h["mashq_idx"] = keyingi
        ks = SOZLAR[keyingi]
        await query.message.reply_text(
            f"«{ks['soz']}» so‘zining tarjimasi?",
            reply_markup=mashq_klaviaturasi(keyingi, ks["variantlar"]),
        )
    else:
        await query.message.reply_text(
            f"Mashq tugadi! Natija: {h['togri_soni']} / {jami_soni}"
        )

async def lugatim(update: Update, context: ContextTypes.DEFAULT_TYPE):
    h = foydalanuvchi_ol(update.effective_user.id)
    if not h["lugat"]:
        await update.message.reply_text("Shaxsiy lug‘atingiz hali bo‘sh. /bugun dan so‘z saqlang.")
        return
    royxat = "\n".join(f"• {w}" for w in sorted(h["lugat"]))
    await update.message.reply_text(f"Saqlangan so‘zlar:\n{royxat}")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("bugun", bugun))
app.add_handler(CommandHandler("mashq", mashq))
app.add_handler(CommandHandler("lugatim", lugatim))
app.add_handler(CallbackQueryHandler(soz_tugmalari, pattern="^(save|next)_"))
app.add_handler(CallbackQueryHandler(mashq_javob, pattern="^m_"))

print("Lug‘at murabbiyi boti ishga tushdi...")
app.run_polling()