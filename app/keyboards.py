from __future__ import annotations

from telebot import types


def main_menu(is_admin: bool = False) -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("📐 Yangi loyiha", "🤖 AI konsultant")
    kb.row("📁 Loyihalarim", "📊 Tez smeta")
    kb.row("ℹ️ Bot haqida", "🧹 Tozalash")
    if is_admin:
        kb.row("👑 Admin statistika", "📣 Broadcast")
    return kb


def home_type() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.row("Studio", "1 xonali", "2 xonali")
    kb.row("3 xonali", "4+ xonali", "Hovli")
    return kb


def repair_type() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.row("Econom", "Standard", "Premium")
    kb.row("Luxury")
    return kb


def style() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.row("Modern", "Minimal", "Classic")
    kb.row("Loft", "Scandinavian", "Japandi")
    return kb


def yes_no() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.row("Ha", "Yo'q")
    return kb


def project_actions(project_id: int) -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("💰 Smeta", callback_data=f"estimate:{project_id}"),
        types.InlineKeyboardButton("📦 Material", callback_data=f"materials:{project_id}"),
        types.InlineKeyboardButton("⚡ Elektr", callback_data=f"electric:{project_id}"),
        types.InlineKeyboardButton("🛋 Mebel", callback_data=f"furniture:{project_id}"),
        types.InlineKeyboardButton("🎨 Dizayn", callback_data=f"design:{project_id}"),
        types.InlineKeyboardButton("📄 PDF", callback_data=f"pdf:{project_id}"),
    )
    return kb


def projects_list(projects: list[dict]) -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    for p in projects:
        kb.add(types.InlineKeyboardButton(f"#{p['id']} — {p['title']}", callback_data=f"open:{p['id']}"))
    return kb
