# DomIQ Pro Max Telegram Bot

Uy remonti bo'yicha professional Telegram bot: xona o'lchami, dizayn, elektr, mebel, material, smeta, PDF hisobot va AI konsultant.

## Funksiyalar

- Yangi loyiha wizard: uy turi, maydon, shift, xona, sanuzel, remont darajasi, dizayn uslubi, smart-home
- Smeta: ish haqi, material, elektr, mebel, dizayn, zaxira va jami summa
- Materiallar ro'yxati: pol, shift, devor, bo'yoq, gruntovka, shpaklyovka, kabel, spot va boshqalar
- Elektr reja: kabel, rozetka, viklyuchatel, LED, smart-home tavsiyalari
- Mebel reja: xonani joylashtirish bo'yicha maslahat
- Dizayn konsepsiya: Modern, Minimal, Classic, Loft, Scandinavian, Japandi
- PDF hisobot
- AI konsultant: OPENAI_API_KEY bo'lsa real AI, bo'lmasa offline maslahat
- Admin statistika va broadcast

## O'rnatish

```bash
cd domiq_pro_max
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
nano .env
```

`.env` ichini to'ldiring:

```env
BOT_TOKEN=123456:ABCDEF
ADMIN_ID=123456789
DATABASE_PATH=domiq_pro.db
OPENAI_API_KEY=sk-your-key
OPENAI_MODEL=gpt-5.5
```

AI ishlashi uchun OpenAI API kalitini `.env` da saqlang. API kalitni kod ichiga yozmang.

## Ishga tushirish

```bash
python -m app.main
```

## Admin buyruqlar

```text
/stats
/broadcast Sizning xabaringiz
```

## Production uchun systemd

`/etc/systemd/system/domiq.service`:

```ini
[Unit]
Description=DomIQ Pro Max Telegram Bot
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/domiq_pro_max
Environment="PATH=/home/ubuntu/domiq_pro_max/.venv/bin"
ExecStart=/home/ubuntu/domiq_pro_max/.venv/bin/python -m app.main
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Ishga tushirish:

```bash
sudo systemctl daemon-reload
sudo systemctl enable domiq
sudo systemctl start domiq
sudo systemctl status domiq
journalctl -u domiq -f
```

## Eslatma

Bu bot dastlab SQLite bilan ishlaydi, shuning uchun tez ishga tushadi. Keyingi bosqichda PostgreSQL, Web App admin panel, to'lov, buyurtma statuslari va usta CRM qo'shish mumkin.
# AI_bot
