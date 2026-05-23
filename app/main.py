from __future__ import annotations

import logging
from typing import Callable

import telebot
from telebot import types

from app.ai_service import ask_ai
from app.config import settings
from app.database import (
    all_user_ids,
    create_project,
    get_project,
    init_db,
    list_projects,
    save_ai_message,
    stats,
    upsert_user,
)
from app.keyboards import home_type, main_menu, project_actions, projects_list, repair_type, style, yes_no
from app.pdf_service import generate_pdf
from app.services import (
    build_design,
    build_electric,
    build_estimate,
    build_furniture,
    build_materials,
    build_summary,
    calculate_project,
    parse_float,
    parse_int,
    quick_estimate,
)
from app.states import Session, get_session, reset_session

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
bot = telebot.TeleBot(settings.bot_token, parse_mode="HTML")

StepHandler = Callable[[types.Message, Session], None]


def is_admin(user_id: int) -> bool:
    return settings.admin_id and user_id == settings.admin_id


def user_title(message: types.Message) -> str:
    first = message.from_user.first_name or ""
    last = message.from_user.last_name or ""
    return f"{first} {last}".strip() or "DomIQ user"


@bot.message_handler(commands=["start"])
def start(message: types.Message) -> None:
    upsert_user(message.from_user.id, user_title(message), message.from_user.username)
    reset_session(message.from_user.id)
    text = (
        "🏠 <b>DomIQ Pro Max</b>\n\n"
        "Men uy remonti bo'yicha smart yordamchiman:\n"
        "• xona o'lchami asosida smeta\n"
        "• dizayn konsepsiya\n"
        "• elektr va yoritish rejasi\n"
        "• mebel joylashuvi\n"
        "• materiallar ro'yxati\n"
        "• PDF hisobot\n"
        "• AI konsultant\n\n"
        "Boshlash uchun <b>📐 Yangi loyiha</b> ni bosing."
    )
    bot.send_message(message.chat.id, text, reply_markup=main_menu(is_admin(message.from_user.id)))


@bot.message_handler(commands=["help"])
def help_command(message: types.Message) -> None:
    bot.send_message(
        message.chat.id,
        "Buyruqlar:\n/start — bosh menyu\n/stats — admin statistika\n/broadcast matn — admin xabar yuborish",
        reply_markup=main_menu(is_admin(message.from_user.id)),
    )


@bot.message_handler(commands=["stats"])
def stats_command(message: types.Message) -> None:
    if not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, "Bu buyruq faqat admin uchun.")
        return
    s = stats()
    bot.send_message(
        message.chat.id,
        f"👑 <b>Admin statistika</b>\n\nUsers: <b>{s['users']}</b>\nProjects: <b>{s['projects']}</b>\nAI messages: <b>{s['ai_messages']}</b>",
    )


@bot.message_handler(commands=["broadcast"])
def broadcast_command(message: types.Message) -> None:
    if not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, "Bu buyruq faqat admin uchun.")
        return
    text = message.text.replace("/broadcast", "", 1).strip()
    if not text:
        bot.send_message(message.chat.id, "Format: /broadcast Assalomu alaykum...")
        return
    sent = 0
    for user_id in all_user_ids():
        try:
            bot.send_message(user_id, text)
            sent += 1
        except Exception as exc:
            logging.warning("broadcast failed for %s: %s", user_id, exc)
    bot.send_message(message.chat.id, f"📣 Xabar yuborildi: {sent} ta user")


@bot.message_handler(func=lambda m: m.text == "📐 Yangi loyiha")
def new_project(message: types.Message) -> None:
    session = get_session(message.from_user.id)
    session.mode = "project"
    session.step = "home_type"
    session.data = {}
    bot.send_message(message.chat.id, "Uy turini tanlang:", reply_markup=home_type())


@bot.message_handler(func=lambda m: m.text == "🤖 AI konsultant")
def ai_mode(message: types.Message) -> None:
    session = get_session(message.from_user.id)
    session.mode = "ai"
    session.step = "question"
    session.data = {}
    bot.send_message(
        message.chat.id,
        "🤖 Savolingizni yozing. Masalan:\n<code>45 m² 2 xonali uy uchun Modern dizayn va elektr reja ber</code>",
        reply_markup=types.ReplyKeyboardRemove(),
    )


@bot.message_handler(func=lambda m: m.text == "📊 Tez smeta")
def quick_mode(message: types.Message) -> None:
    session = get_session(message.from_user.id)
    session.mode = "quick"
    session.step = "area"
    session.data = {}
    bot.send_message(message.chat.id, "Maydonni m² da yozing. Masalan: 72", reply_markup=types.ReplyKeyboardRemove())


@bot.message_handler(func=lambda m: m.text == "📁 Loyihalarim")
def my_projects(message: types.Message) -> None:
    projects = list_projects(message.from_user.id)
    if not projects:
        bot.send_message(message.chat.id, "Sizda hali loyiha yo'q. 📐 Yangi loyiha yarating.")
        return
    bot.send_message(message.chat.id, "📁 Loyihalaringiz:", reply_markup=projects_list(projects))


@bot.message_handler(func=lambda m: m.text == "ℹ️ Bot haqida")
def about(message: types.Message) -> None:
    bot.send_message(
        message.chat.id,
        "🏠 <b>DomIQ Pro Max</b> — remont, dizayn, elektr, mebel va material bo'yicha AI yordamchi.\n\n"
        "Bu bot real usta o'rnini to'liq bosmaydi, lekin loyiha oldidan smeta, reja va materiallarni aniqroq tushunishga yordam beradi.",
    )


@bot.message_handler(func=lambda m: m.text == "🧹 Tozalash")
def clear(message: types.Message) -> None:
    reset_session(message.from_user.id)
    bot.send_message(message.chat.id, "Sessiya tozalandi.", reply_markup=main_menu(is_admin(message.from_user.id)))


@bot.message_handler(func=lambda m: m.text == "👑 Admin statistika")
def admin_stats_button(message: types.Message) -> None:
    stats_command(message)


@bot.message_handler(func=lambda m: m.text == "📣 Broadcast")
def admin_broadcast_button(message: types.Message) -> None:
    if not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, "Bu bo'lim faqat admin uchun.")
        return
    session = get_session(message.from_user.id)
    session.mode = "broadcast"
    session.step = "text"
    bot.send_message(message.chat.id, "Yuboriladigan matnni yozing:", reply_markup=types.ReplyKeyboardRemove())


def handle_project_steps(message: types.Message, session: Session) -> None:
    step = session.step
    text = (message.text or "").strip()

    if step == "home_type":
        session.data["home_type"] = text
        session.step = "area"
        bot.send_message(message.chat.id, "Umumiy maydonni m² da yozing. Masalan: 68.5", reply_markup=types.ReplyKeyboardRemove())
        return

    if step == "area":
        value = parse_float(text)
        if not value:
            bot.send_message(message.chat.id, "Maydon musbat son bo'lishi kerak. Masalan: 68.5")
            return
        session.data["area"] = value
        session.step = "height"
        bot.send_message(message.chat.id, "Shift balandligini metrda yozing. Masalan: 2.8")
        return

    if step == "height":
        value = parse_float(text)
        if not value or value < 2 or value > 5:
            bot.send_message(message.chat.id, "Shift balandligi odatda 2–5 m oralig'ida bo'ladi. Masalan: 2.8")
            return
        session.data["height"] = value
        session.step = "rooms"
        bot.send_message(message.chat.id, "Xonalar sonini yozing. Masalan: 3")
        return

    if step == "rooms":
        value = parse_int(text)
        if value is None or value < 1 or value > 20:
            bot.send_message(message.chat.id, "Xonalar soni 1–20 oralig'ida bo'lsin.")
            return
        session.data["rooms"] = value
        session.step = "bathrooms"
        bot.send_message(message.chat.id, "Sanuzel/vanna sonini yozing. Masalan: 1")
        return

    if step == "bathrooms":
        value = parse_int(text)
        if value is None or value > 10:
            bot.send_message(message.chat.id, "Sanuzel sonini to'g'ri yozing. Masalan: 1")
            return
        session.data["bathrooms"] = value
        session.step = "repair_type"
        bot.send_message(message.chat.id, "Remont darajasini tanlang:", reply_markup=repair_type())
        return

    if step == "repair_type":
        if text not in {"Econom", "Standard", "Premium", "Luxury"}:
            bot.send_message(message.chat.id, "Iltimos, menyudan tanlang.", reply_markup=repair_type())
            return
        session.data["repair_type"] = text
        session.step = "style"
        bot.send_message(message.chat.id, "Dizayn uslubini tanlang:", reply_markup=style())
        return

    if step == "style":
        if text not in {"Modern", "Minimal", "Classic", "Loft", "Scandinavian", "Japandi"}:
            bot.send_message(message.chat.id, "Iltimos, menyudan tanlang.", reply_markup=style())
            return
        session.data["style"] = text
        session.step = "smart_home"
        bot.send_message(message.chat.id, "Smart-home kerakmi?", reply_markup=yes_no())
        return

    if step == "smart_home":
        if text not in {"Ha", "Yo'q"}:
            bot.send_message(message.chat.id, "Ha yoki Yo'q ni tanlang.", reply_markup=yes_no())
            return
        session.data["smart_home"] = text
        estimate = calculate_project(session.data)
        project_id = create_project(message.from_user.id, session.data, estimate)
        project = get_project(project_id, message.from_user.id)
        reset_session(message.from_user.id)
        bot.send_message(message.chat.id, build_summary(project), reply_markup=project_actions(project_id))
        bot.send_message(message.chat.id, "Bosh menyu:", reply_markup=main_menu(is_admin(message.from_user.id)))
        notify_admin(message, project)
        return


def notify_admin(message: types.Message, project: dict) -> None:
    if not settings.admin_id:
        return
    try:
        bot.send_message(
            settings.admin_id,
            "🆕 <b>Yangi DomIQ loyiha</b>\n"
            f"User: <b>{user_title(message)}</b> (@{message.from_user.username})\n"
            f"Telegram ID: <code>{message.from_user.id}</code>\n\n"
            f"{build_summary(project)}",
            reply_markup=project_actions(project["id"]),
        )
    except Exception as exc:
        logging.warning("admin notify failed: %s", exc)


def handle_ai(message: types.Message, session: Session) -> None:
    question = (message.text or "").strip()
    if question.lower() in {"stop", "menu", "menyu", "/start"}:
        reset_session(message.from_user.id)
        bot.send_message(message.chat.id, "Bosh menyu:", reply_markup=main_menu(is_admin(message.from_user.id)))
        return
    bot.send_chat_action(message.chat.id, "typing")
    answer = ask_ai(question)
    save_ai_message(message.from_user.id, question, answer)
    bot.send_message(message.chat.id, f"🤖 <b>AI maslahat</b>\n\n{answer}\n\nMenyuga qaytish: /start")


def handle_quick(message: types.Message, session: Session) -> None:
    text = (message.text or "").strip()
    if session.step == "area":
        area = parse_float(text)
        if not area:
            bot.send_message(message.chat.id, "Maydonni son bilan yozing. Masalan: 72")
            return
        session.data["area"] = area
        session.step = "repair_type"
        bot.send_message(message.chat.id, "Remont darajasini tanlang:", reply_markup=repair_type())
        return
    if session.step == "repair_type":
        if text not in {"Econom", "Standard", "Premium", "Luxury"}:
            bot.send_message(message.chat.id, "Menyudan tanlang.", reply_markup=repair_type())
            return
        result = quick_estimate(float(session.data["area"]), text)
        reset_session(message.from_user.id)
        bot.send_message(message.chat.id, result, reply_markup=main_menu(is_admin(message.from_user.id)))


def handle_broadcast_text(message: types.Message, session: Session) -> None:
    text = (message.text or "").strip()
    sent = 0
    for user_id in all_user_ids():
        try:
            bot.send_message(user_id, text)
            sent += 1
        except Exception as exc:
            logging.warning("broadcast failed for %s: %s", user_id, exc)
    reset_session(message.from_user.id)
    bot.send_message(message.chat.id, f"📣 Xabar yuborildi: {sent} ta user", reply_markup=main_menu(True))


@bot.message_handler(content_types=["text"])
def text_router(message: types.Message) -> None:
    upsert_user(message.from_user.id, user_title(message), message.from_user.username)
    session = get_session(message.from_user.id)
    if session.mode == "project":
        handle_project_steps(message, session)
        return
    if session.mode == "ai":
        handle_ai(message, session)
        return
    if session.mode == "quick":
        handle_quick(message, session)
        return
    if session.mode == "broadcast" and is_admin(message.from_user.id):
        handle_broadcast_text(message, session)
        return
    bot.send_message(message.chat.id, "Menyudan tanlang yoki /start bosing.", reply_markup=main_menu(is_admin(message.from_user.id)))


@bot.callback_query_handler(func=lambda c: True)
def callbacks(call: types.CallbackQuery) -> None:
    try:
        action, raw_id = call.data.split(":", 1)
        project_id = int(raw_id)
    except Exception:
        bot.answer_callback_query(call.id, "Noto'g'ri callback")
        return

    project = get_project(project_id) if is_admin(call.from_user.id) else get_project(project_id, call.from_user.id)
    if not project:
        bot.answer_callback_query(call.id, "Loyiha topilmadi")
        return

    if action == "open":
        bot.send_message(call.message.chat.id, build_summary(project), reply_markup=project_actions(project_id))
    elif action == "estimate":
        bot.send_message(call.message.chat.id, build_estimate(project))
    elif action == "materials":
        bot.send_message(call.message.chat.id, build_materials(project))
    elif action == "electric":
        bot.send_message(call.message.chat.id, build_electric(project))
    elif action == "furniture":
        bot.send_message(call.message.chat.id, build_furniture(project))
    elif action == "design":
        bot.send_message(call.message.chat.id, build_design(project))
    elif action == "pdf":
        bot.send_chat_action(call.message.chat.id, "upload_document")
        path = generate_pdf(project)
        with open(path, "rb") as file:
            bot.send_document(call.message.chat.id, file, caption=f"📄 DomIQ loyiha #{project_id} PDF hisoboti")
    bot.answer_callback_query(call.id)


def main() -> None:
    init_db()
    logging.info("DomIQ Pro Max started")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)


if __name__ == "__main__":
    main()
