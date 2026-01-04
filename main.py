import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "8153059915:AAHjn02KCUgT9EKS1VGiwPCZoyeP9QwcMl8"

with open("questions.json", "r", encoding="utf-8") as f:
    QUESTIONS = json.load(f)

QUESTIONS_PER_PAGE = 5  # Hər qrup 5 sual


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 Tarix Test Botuna xoş gəldin!\n\n"
        "Testə başlamaq üçün /test yaz."
    )


async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["index"] = 0
    context.user_data["correct"] = 0
    context.user_data["wrong"] = 0

    await send_next_group(update.message, context)


async def send_next_group(message, context):
    idx = context.user_data["index"]
    group = QUESTIONS[idx: idx + QUESTIONS_PER_PAGE]

    for i, q in enumerate(group):
        keyboard = [
            [InlineKeyboardButton(opt, callback_data=f"{idx + i}-{j}")]
            for j, opt in enumerate(q["options"])
        ]
        await message.reply_text(
            f"📝 Sual {idx + i + 1}:\n{q['question']}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # Sonrakı qrup düyməsi, əgər qrup bitməyibsə
    if idx + QUESTIONS_PER_PAGE < len(QUESTIONS):
        await message.reply_text(
            "➡️ Növbəti 5 sual üçün aşağıdakı düyməyə klik et",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("Növbəti 5 sual", callback_data="next_group")]]
            )
        )


async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "next_group":
        context.user_data["index"] += QUESTIONS_PER_PAGE
        await send_next_group(query.message, context)
        return

    # callback_data = "sual_index-option_index"
    sual_idx, option_idx = map(int, data.split("-"))
    q = QUESTIONS[sual_idx]
    selected_text = q["options"][option_idx]

    if selected_text == q["correctText"]:
        context.user_data["correct"] += 1
        await query.edit_message_text(f"✅ Düzgün cavab\n\n{q['question']}")
    else:
        context.user_data["wrong"] += 1
        await query.edit_message_text(
            f"❌ Səhv cavab\n\nDüzgün cavab: {q['correctText']}\n\n{q['question']}"
        )

    # Əgər son sual bitibsə, nəticəni göstər
    if sual_idx + 1 == len(QUESTIONS):
        await query.message.reply_text(
            f"🎉 Test bitdi!\n\n"
            f"✅ Düzgün: {context.user_data['correct']}\n"
            f"❌ Səhv: {context.user_data['wrong']}\n"
            f"📊 Cəmi sual: {len(QUESTIONS)}"
        )


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("test", test))
    app.add_handler(CallbackQueryHandler(answer))

    print("Bot işləyir...")
    app.run_polling()


if __name__ == "__main__":
    main()
