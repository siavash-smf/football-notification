# Football Match Daily Notification Bot

هر روز ساعت ۶ صبح به وقت ونکوور، لیست بازی‌های امروز و فردا را هم از طریق Telegram و هم به صورت push notification روی iPhone دریافت می‌کنی.

**لیگ‌های پوشش داده‌شده:**
Champions League، Europa League، Conference League، Premier League، FA Cup، EFL Cup، La Liga، World Cup

---

## راه‌اندازی — مرحله به مرحله

### مرحله ۱ — دریافت Football Data API Key

1. به [football-data.org](https://www.football-data.org/client/register) برو
2. یک حساب رایگان بساز
3. بعد از تأیید ایمیل، API key در داشبورد پروفایل نمایش داده می‌شه
4. آن را کپی کن (مقدار `FOOTBALL_DATA_API_KEY`)

---

### مرحله ۲ — ساخت Telegram Bot

1. در Telegram جستجو کن: **@BotFather**
2. پیام `/newbot` بفرست
3. یک اسم برای ربات انتخاب کن (مثلاً `Football Notify`)
4. یک username با پسوند `_bot` بده (مثلاً `my_football_notify_bot`)
5. BotFather یک token به شکل `123456789:ABCdef...` می‌فرسته
6. آن را کپی کن (مقدار `TELEGRAM_BOT_TOKEN`)

---

### مرحله ۳ — دریافت Telegram Chat ID

1. در Telegram جستجو کن: **@userinfobot**
2. پیام `/start` بفرست
3. عدد User ID که نمایش می‌ده را کپی کن (مقدار `TELEGRAM_CHAT_ID`)
4. حتماً به ربات خودت پیام `/start` بفرست تا فعال بشه

---

### مرحله ۴ — نصب اپ ntfy روی iPhone

1. App Store → جستجو **ntfy** → نصب
2. اپ را باز کن → روی **+** بزن
3. یک اسم unique برای topic انتخاب کن (مثلاً `football-siavash-2025`)
4. این اسم را کپی کن (مقدار `NTFY_TOPIC`) — **هر کس این اسم را بدونه می‌تونه notification بفرسته، پس یه اسم غیرقابل حدس انتخاب کن**
5. در تنظیمات iPhone اجازه notification به اپ ntfy بده

---

### مرحله ۵ — ساخت GitHub Repository

1. به [github.com](https://github.com) برو و یک repo جدید بساز
2. تمام فایل‌های پروژه را آپلود کن:
   - `notify.py`
   - `requirements.txt`
   - `.github/workflows/football_notify.yml`
   - `README.md`

---

### مرحله ۶ — اضافه کردن GitHub Secrets

1. در repo → **Settings** → **Secrets and variables** → **Actions**
2. روی **New repository secret** کلیک کن و این ۴ مقدار را اضافه کن:

| نام Secret | مقدار |
|------------|-------|
| `FOOTBALL_DATA_API_KEY` | API key از football-data.org |
| `TELEGRAM_BOT_TOKEN` | Token از BotFather |
| `TELEGRAM_CHAT_ID` | User ID از @userinfobot |
| `NTFY_TOPIC` | اسم topic که در اپ ntfy وارد کردی |

---

### مرحله ۷ — تست دستی

1. در repo → تب **Actions**
2. روی **Daily Football Notifications** کلیک کن
3. روی **Run workflow** → **Run workflow** کلیک کن
4. چند ثانیه صبر کن — باید هم در Telegram پیام بیاد هم روی iPhone notification بیاد

---

## زمان‌بندی خودکار

اجرا می‌شه هر روز ساعت **۱۴:۰۰ UTC** = **۶ صبح PST** (زمستان) / **۷ صبح PDT** (تابستان).

> GitHub Actions ممکنه تا ۱۵ دقیقه تأخیر داشته باشه در ساعات پر ترافیک — این طبیعیه.

---

## نمونه پیام Telegram

```
⚽ بازی‌های فوتبال
شنبه، 26 آوریل 2025

📅 بازی‌های امروز

🏆 لیگ قهرمانان اروپا ⭐
──────────────────────────────
🕐 11:45  |  Arsenal  🆚  PSG
🕐 14:00  |  Real Madrid  🆚  Bayern Munich

🏆 لیگ برتر انگلیس 🏴󠁧󠁢󠁥󠁮󠁧󠁿
──────────────────────────────
🕐 09:30  |  Man City  🆚  Liverpool

📅 بازی‌های فردا

🏆 لیگ برتر انگلیس 🏴󠁧󠁢󠁥󠁮󠁧󠁿
──────────────────────────────
🕐 12:00  |  Chelsea  🆚  Arsenal

🕰 ساعت‌ها به وقت ونکوور (PT)
```

## نمونه notification روی iPhone (ntfy)

```
Title:   ⚽ بازی‌های فوتبال امروز
Message: امروز: ۲ CL، ۱ PL
         فردا: ۱ PL
```

---

## رفع مشکل

| مشکل | راه‌حل |
|------|--------|
| خطای `KeyError` در logs | یک Secret اضافه نشده یا اشتباه نوشته شده — مرحله ۶ را چک کن |
| پیام Telegram نمی‌آد | به ربات پیام `/start` فرستادی؟ Chat ID درسته؟ |
| notification ntfy نمی‌آد | Topic name در اپ و در Secret یکی‌ان؟ اجازه notification داده شده؟ |
| بازی نشون نمی‌ده | ممکنه امروز واقعاً بازی نباشه، یا لیگ در این فصل فعال نیست |
| API خطای ۴۰۱ می‌ده | API key اشتباهه یا منقضی شده |
