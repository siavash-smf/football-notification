import os
import sys
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

import requests

# ── Config ────────────────────────────────────────────────────────────────────

FOOTBALL_API_KEY = os.environ["FOOTBALL_DATA_API_KEY"]
TELEGRAM_TOKEN   = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
NTFY_TOPIC       = os.environ["NTFY_TOPIC"]

FOOTBALL_URL  = "https://api.football-data.org/v4/matches"
TELEGRAM_URL  = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
NTFY_URL      = f"https://ntfy.sh/{NTFY_TOPIC}"

COMPETITION_CODES = "CL,EL,ECL,PL,FAC,ELC,PD,WC"

COMPETITION_ORDER = [
    ("CL",  "لیگ قهرمانان اروپا ⭐"),
    ("EL",  "لیگ اروپا 🟠"),
    ("ECL", "لیگ کنفرانس اروپا 🔵"),
    ("PL",  "لیگ برتر انگلیس 🏴󠁧󠁢󠁥󠁮󠁧󠁿"),
    ("FAC", "جام حذفی FA 🏆"),
    ("ELC", "جام اتحادیه انگلیس 🥇"),
    ("PD",  "لالیگا 🇪🇸"),
    ("WC",  "جام جهانی فیفا 🌍"),
]

COMP_SHORT = {
    "CL": "CL", "EL": "EL", "ECL": "ECL",
    "PL": "PL", "FAC": "FA Cup", "ELC": "EFL Cup",
    "PD": "La Liga", "WC": "World Cup",
}

VANCOUVER_TZ = ZoneInfo("America/Vancouver")

WEEKDAYS_FA = {
    0: "دوشنبه", 1: "سه‌شنبه", 2: "چهارشنبه",
    3: "پنج‌شنبه", 4: "جمعه", 5: "شنبه", 6: "یکشنبه",
}

MONTHS_FA = {
    1: "ژانویه", 2: "فوریه", 3: "مارس", 4: "آوریل",
    5: "مه", 6: "ژوئن", 7: "ژوئیه", 8: "اوت",
    9: "سپتامبر", 10: "اکتبر", 11: "نوامبر", 12: "دسامبر",
}

# ── Time helpers ──────────────────────────────────────────────────────────────

def today_and_tomorrow() -> tuple[str, str]:
    now = datetime.now(VANCOUVER_TZ)
    today    = now.strftime("%Y-%m-%d")
    tomorrow = (now + timedelta(days=1)).strftime("%Y-%m-%d")
    return today, tomorrow


def utc_to_vancouver(utc_str: str) -> str:
    try:
        dt_utc = datetime.strptime(utc_str, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=timezone.utc
        )
        return dt_utc.astimezone(VANCOUVER_TZ).strftime("%H:%M")
    except Exception:
        return "؟"


def format_date_fa(date_str: str) -> str:
    d = datetime.strptime(date_str, "%Y-%m-%d")
    return f"{WEEKDAYS_FA[d.weekday()]}، {d.day} {MONTHS_FA[d.month]} {d.year}"

# ── Data fetching ─────────────────────────────────────────────────────────────

def fetch_matches(date_from: str, date_to: str) -> list[dict]:
    resp = requests.get(
        FOOTBALL_URL,
        params={"dateFrom": date_from, "dateTo": date_to, "competitions": COMPETITION_CODES},
        headers={"X-Auth-Token": FOOTBALL_API_KEY},
        timeout=15,
    )
    if resp.status_code == 429:
        print("Rate limit hit on football-data.org")
        sys.exit(1)
    if resp.status_code != 200:
        print(f"Football API error {resp.status_code}: {resp.text[:200]}")
        sys.exit(1)
    return resp.json().get("matches", [])


def group_matches(matches: list[dict], today: str, tomorrow: str) -> dict[str, dict[str, list]]:
    grouped: dict[str, dict[str, list]] = {today: {}, tomorrow: {}}
    for m in matches:
        utc_date = m.get("utcDate", "")
        code     = m.get("competition", {}).get("code", "")
        if not utc_date or not code:
            continue
        try:
            dt = datetime.strptime(utc_date, "%Y-%m-%dT%H:%M:%SZ").replace(
                tzinfo=timezone.utc
            ).astimezone(VANCOUVER_TZ)
            day = dt.strftime("%Y-%m-%d")
        except Exception:
            continue
        if day in grouped:
            grouped[day].setdefault(code, []).append(m)
    return grouped

# ── Message building ──────────────────────────────────────────────────────────

def _section(day_label: str, day_grouped: dict[str, list]) -> list[str]:
    lines = [f"\n📅 {day_label}"]
    has_matches = False
    for code, fa_name in COMPETITION_ORDER:
        comp_matches = day_grouped.get(code)
        if not comp_matches:
            continue
        has_matches = True
        lines.append(f"\n🏆 {fa_name}")
        lines.append("─" * 30)
        for m in sorted(comp_matches, key=lambda x: x.get("utcDate", "")):
            home = (m.get("homeTeam", {}).get("shortName")
                    or m.get("homeTeam", {}).get("name", "؟"))
            away = (m.get("awayTeam", {}).get("shortName")
                    or m.get("awayTeam", {}).get("name", "؟"))
            time = utc_to_vancouver(m.get("utcDate", ""))
            lines.append(f"🕐 {time}  |  {home}  🆚  {away}")
    if not has_matches:
        lines.append("❌ بازی‌ای برگزار نمی‌شود")
    return lines


def build_telegram_message(today: str, tomorrow: str, grouped: dict) -> str:
    header = f"⚽ بازی‌های فوتبال\n{format_date_fa(today)}"
    lines  = [header]
    lines += _section("بازی‌های امروز", grouped[today])
    lines += _section("بازی‌های فردا",  grouped[tomorrow])
    lines.append(f"\n🕰 ساعت‌ها به وقت ونکوور (PT)")
    return "\n".join(lines)


def build_ntfy_summary(today: str, tomorrow: str, grouped: dict) -> tuple[str, str]:
    def count_str(day_grouped: dict) -> str:
        parts = []
        for code, _ in COMPETITION_ORDER:
            n = len(day_grouped.get(code, []))
            if n:
                parts.append(f"{n} {COMP_SHORT[code]}")
        return "، ".join(parts) if parts else "بدون بازی"

    today_str    = count_str(grouped[today])
    tomorrow_str = count_str(grouped[tomorrow])
    title   = "⚽ بازی‌های فوتبال امروز"
    message = f"امروز: {today_str}\nفردا: {tomorrow_str}"
    return title, message

# ── Sending ───────────────────────────────────────────────────────────────────

def send_telegram(text: str) -> None:
    resp = requests.post(
        TELEGRAM_URL,
        json={"chat_id": TELEGRAM_CHAT_ID, "text": text},
        timeout=15,
    )
    if resp.status_code != 200:
        print(f"Telegram error {resp.status_code}: {resp.text[:200]}")
        sys.exit(1)
    print("Telegram: sent.")


def send_ntfy(title: str, message: str) -> None:
    resp = requests.post(
        NTFY_URL,
        data=message.encode("utf-8"),
        headers={"Title": title.encode("utf-8"), "Priority": "default"},
        timeout=15,
    )
    if resp.status_code not in (200, 201):
        print(f"ntfy error {resp.status_code}: {resp.text[:200]}")
        sys.exit(1)
    print("ntfy: sent.")

# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    today, tomorrow = today_and_tomorrow()
    print(f"Fetching matches for {today} and {tomorrow} (Vancouver time)...")

    matches = fetch_matches(today, tomorrow)
    grouped = group_matches(matches, today, tomorrow)

    telegram_msg        = build_telegram_message(today, tomorrow, grouped)
    ntfy_title, ntfy_msg = build_ntfy_summary(today, tomorrow, grouped)

    print("--- Telegram preview ---")
    print(telegram_msg)
    print("--- ntfy preview ---")
    print(f"Title: {ntfy_title}")
    print(ntfy_msg)
    print("------------------------")

    send_telegram(telegram_msg)
    send_ntfy(ntfy_title, ntfy_msg)


if __name__ == "__main__":
    main()
