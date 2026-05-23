from __future__ import annotations

from typing import Any

PRICE_TABLE = {
    "Econom": {"work": 85000, "material": 130000, "electric": 28000, "furniture": 65000, "design": 12000},
    "Standard": {"work": 160000, "material": 260000, "electric": 55000, "furniture": 150000, "design": 25000},
    "Premium": {"work": 300000, "material": 520000, "electric": 95000, "furniture": 330000, "design": 45000},
    "Luxury": {"work": 520000, "material": 900000, "electric": 160000, "furniture": 650000, "design": 90000},
}

STYLE_DATA = {
    "Modern": {
        "colors": "oq, graphite, tabiiy yog'och, qora aksent",
        "walls": "tekis bo'yoq, TV zona uchun panel, yashirin LED chiziq",
        "floor": "32/33 klass laminat yoki SPC vinil",
        "lighting": "spot + lineer LED + dekorativ bra",
        "furniture": "modul shkaf, soft divan, minimal TV tumbasi",
    },
    "Minimal": {
        "colors": "oq, bej, och kulrang, tabiiy eman",
        "walls": "ortiqcha naqshsiz silliq devorlar",
        "floor": "och rangli laminat yoki parket",
        "lighting": "yashirin LED va kam sonli spotlar",
        "furniture": "kam mebel, yopiq saqlash tizimi, toza chiziqlar",
    },
    "Classic": {
        "colors": "ivory, krem, oltin aksent, jigarrang",
        "walls": "molding, dekorativ bo'yoq, klassik oboy",
        "floor": "parket ko'rinishidagi laminat",
        "lighting": "lyustra + bra + yumshoq issiq nur",
        "furniture": "klassik divan, kreslo, vitrinali shkaf",
    },
    "Loft": {
        "colors": "beton kulrang, qora, g'isht, to'q yog'och",
        "walls": "dekorativ g'isht yoki mikrocement",
        "floor": "to'q laminat yoki mikrocement",
        "lighting": "trek chiroqlar, qora metall armatura",
        "furniture": "teri divan, metall-yog'och stol, ochiq javon",
    },
    "Scandinavian": {
        "colors": "oq, sut rang, och yog'och, pastel aksent",
        "walls": "och rangli bo'yoq, tabiiy tekstura",
        "floor": "och eman laminat",
        "lighting": "3000K issiq nur, pol lampalari",
        "furniture": "matoli divan, yog'och stol, yengil javon",
    },
    "Japandi": {
        "colors": "qum rang, warm white, walnut, soft black",
        "walls": "tabiiy tekstura, sokin ranglar",
        "floor": "issiq yog'och teksturasi",
        "lighting": "yumshoq tarqalgan nur",
        "furniture": "past mebel, yog'och, tabiiy matolar",
    },
}

ROOM_RULES = {
    "living": "Mehmonxona: markaziy divan, TV panel, 2-3 yorug'lik ssenariysi, rozetka TV zonasida ko'proq bo'lsin.",
    "kitchen": "Oshxona: ish uchburchagi — moyka, plita, muzlatkich; plita yonida 2 ta kuchli rozetka, LED lenta kerak.",
    "bedroom": "Yotoqxona: krovat ikki yonida rozetka, yumshoq nur, shkaf eshigi ochilish joyi hisobga olinsin.",
    "bathroom": "Sanuzel: namlikdan himoyalangan IP44+ yoritish, gidroizolyatsiya, ventilyatsiya majburiy.",
    "hall": "Koridor: katta oyna, yopiq poyabzal shkafi, sensorli nur yoki spotlar.",
}


def money(value: float | int) -> str:
    return f"{int(value):,}".replace(",", " ") + " so'm"


def parse_float(text: str) -> float | None:
    try:
        value = float(text.replace(",", ".").strip())
        return value if value > 0 else None
    except ValueError:
        return None


def parse_int(text: str) -> int | None:
    try:
        value = int(text.strip())
        return value if value >= 0 else None
    except ValueError:
        return None


def calculate_project(data: dict[str, Any]) -> dict[str, Any]:
    area = float(data["area"])
    height = float(data["height"])
    rooms = int(data["rooms"])
    bathrooms = int(data["bathrooms"])
    repair = data["repair_type"]
    prices = PRICE_TABLE[repair]

    perimeter = round((area ** 0.5) * 4, 2)
    wall_area = round(perimeter * height * 0.92, 2)
    ceiling_area = round(area * 1.03, 2)
    floor_area = round(area * 1.08, 2)

    work = area * prices["work"]
    materials = area * prices["material"]
    electric = area * prices["electric"] + rooms * 180000 + bathrooms * 350000
    furniture = area * prices["furniture"]
    design = area * prices["design"]
    contingency = (work + materials + electric + furniture + design) * 0.08
    total = work + materials + electric + furniture + design + contingency

    return {
        "area": area,
        "height": height,
        "perimeter": perimeter,
        "wall_area": wall_area,
        "ceiling_area": ceiling_area,
        "floor_area": floor_area,
        "paint_liters": round(wall_area / 8, 1),
        "primer_liters": round(wall_area / 10, 1),
        "putty_kg": round(wall_area * 1.2, 1),
        "plaster_kg": round(wall_area * 1.4, 1),
        "cable_m": round(area * 5.5 + rooms * 12, 1),
        "sockets": max(12, rooms * 8 + bathrooms * 3),
        "switches": max(5, rooms * 2 + bathrooms),
        "spotlights": max(6, int(area / 3.5)),
        "led_strip_m": round((area ** 0.5) * 3, 1),
        "doors": max(rooms + bathrooms, 1),
        "work_cost": int(work),
        "materials_cost": int(materials),
        "electric_cost": int(electric),
        "furniture_cost": int(furniture),
        "design_cost": int(design),
        "contingency_cost": int(contingency),
        "total_cost": int(total),
        "min_cost": int(total * 0.9),
        "max_cost": int(total * 1.18),
    }


def build_summary(project: dict[str, Any]) -> str:
    p = project["payload"]
    e = project["estimate"]
    return (
        f"🏠 <b>DomIQ Pro loyiha #{project['id']}</b>\n\n"
        f"Uy turi: <b>{p['home_type']}</b>\n"
        f"Maydon: <b>{p['area']} m²</b>, shift: <b>{p['height']} m</b>\n"
        f"Xonalar: <b>{p['rooms']}</b>, sanuzel: <b>{p['bathrooms']}</b>\n"
        f"Remont darajasi: <b>{p['repair_type']}</b>\n"
        f"Dizayn uslubi: <b>{p['style']}</b>\n"
        f"Smart-home: <b>{p['smart_home']}</b>\n\n"
        f"💰 Taxminiy umumiy budjet: <b>{money(e['total_cost'])}</b>\n"
        f"Real diapazon: <b>{money(e['min_cost'])} — {money(e['max_cost'])}</b>"
    )


def build_estimate(project: dict[str, Any]) -> str:
    e = project["estimate"]
    return (
        "💰 <b>Professional smeta</b>\n\n"
        f"Ish haqi: <b>{money(e['work_cost'])}</b>\n"
        f"Materiallar: <b>{money(e['materials_cost'])}</b>\n"
        f"Elektr ishlari: <b>{money(e['electric_cost'])}</b>\n"
        f"Mebel: <b>{money(e['furniture_cost'])}</b>\n"
        f"Dizayn/proyekt: <b>{money(e['design_cost'])}</b>\n"
        f"Zaxira 8%: <b>{money(e['contingency_cost'])}</b>\n\n"
        f"Jami: <b>{money(e['total_cost'])}</b>\n"
        f"Diapazon: <b>{money(e['min_cost'])} — {money(e['max_cost'])}</b>\n\n"
        "Eslatma: bu avtomatik taxminiy hisob. Yakuniy narx bozor, material brendi va ustalar stavkasiga bog'liq."
    )


def build_materials(project: dict[str, Any]) -> str:
    e = project["estimate"]
    return (
        "📦 <b>Materiallar ro'yxati</b>\n\n"
        f"Pol qoplama: <b>{e['floor_area']} m²</b>\n"
        f"Shift: <b>{e['ceiling_area']} m²</b>\n"
        f"Devor yuzasi: <b>{e['wall_area']} m²</b>\n"
        f"Bo'yoq: <b>{e['paint_liters']} litr</b>\n"
        f"Gruntovka: <b>{e['primer_liters']} litr</b>\n"
        f"Shpaklyovka: <b>{e['putty_kg']} kg</b>\n"
        f"Shtukaturka: <b>{e['plaster_kg']} kg</b>\n"
        f"Eshiklar: <b>{e['doors']} dona</b>\n\n"
        "Tavsiya: materialga kamida 8–12% zaxira qo'shing."
    )


def build_electric(project: dict[str, Any]) -> str:
    e = project["estimate"]
    p = project["payload"]
    smart = "Smart-home uchun alohida past tok liniyasi, router joyi va rele modullarini rejalashtiring." if p["smart_home"] == "Ha" else "Smart-home keyinchalik qo'shilishi uchun bo'sh kanal qoldiring."
    return (
        "⚡ <b>Elektr reja</b>\n\n"
        f"Kabel: <b>{e['cable_m']} metr</b>\n"
        f"Rozetka: <b>{e['sockets']} dona</b>\n"
        f"Viklyuchatel: <b>{e['switches']} dona</b>\n"
        f"Spot chiroq: <b>{e['spotlights']} dona</b>\n"
        f"LED lenta: <b>{e['led_strip_m']} metr</b>\n\n"
        "Muhim: oshxona, konditsioner, kir yuvish mashinasi va boiler uchun alohida avtomat qo'ying.\n"
        f"{smart}"
    )


def build_furniture(project: dict[str, Any]) -> str:
    p = project["payload"]
    area = float(p["area"])
    return (
        "🛋 <b>Mebel reja</b>\n\n"
        f"Uslub: <b>{p['style']}</b>\n"
        f"Taxminiy mebel budjeti: <b>{money(project['estimate']['furniture_cost'])}</b>\n\n"
        "Asosiy tavsiyalar:\n"
        "• Oshxonada yuqori shkaflar shiftgacha bo'lsa, chang yig'ilmaydi.\n"
        "• Yotoqxonada krovat tagida saqlash joyi foydali.\n"
        "• Koridorda yopiq shkaf + oyna xonani kattaroq ko'rsatadi.\n"
        f"• {area} m² uy uchun mebelni devorga yopishtirib emas, yurish yo'lagi 80–90 sm qoldirib joylashtiring."
    )


def build_design(project: dict[str, Any]) -> str:
    p = project["payload"]
    s = STYLE_DATA[p["style"]]
    room_text = "\n".join(f"• {v}" for v in ROOM_RULES.values())
    return (
        "🎨 <b>Dizayn konsepsiya</b>\n\n"
        f"Style: <b>{p['style']}</b>\n"
        f"Ranglar: <b>{s['colors']}</b>\n"
        f"Devor: {s['walls']}\n"
        f"Pol: {s['floor']}\n"
        f"Yoritish: {s['lighting']}\n"
        f"Mebel: {s['furniture']}\n\n"
        "Xonalar bo'yicha:\n"
        f"{room_text}"
    )


def quick_estimate(area: float, repair_type: str) -> str:
    data = {
        "home_type": "Tez smeta",
        "area": area,
        "height": 2.8,
        "rooms": max(1, int(area / 25)),
        "bathrooms": 1,
        "repair_type": repair_type,
        "style": "Modern",
        "smart_home": "Yo'q",
    }
    e = calculate_project(data)
    return (
        f"📊 <b>Tez smeta</b>\n\n"
        f"Maydon: <b>{area} m²</b>\n"
        f"Daraja: <b>{repair_type}</b>\n"
        f"Taxminiy jami: <b>{money(e['total_cost'])}</b>\n"
        f"Diapazon: <b>{money(e['min_cost'])} — {money(e['max_cost'])}</b>"
    )
