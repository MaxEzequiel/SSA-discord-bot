import os

from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")

COOLDOWN_ROLE_ID = int(os.getenv("COOLDOWN"))
SS_BASIC_ROLE_ID = int(os.getenv("SS_BASIC"))
SS_MEDIUM_ROLE_ID = int(os.getenv("SS_MEDIUM"))
SS_ADVANCED_ROLE_ID = int(os.getenv("SS_ADVANCED"))

STAFF_ROLE_ID = int(os.getenv("STAFF"))
ADMIN_ROLE_ID = int(os.getenv("ADMIN"))
HEAD_ADMIN_ROLE_ID = int(os.getenv("HEAD_ADMIN"))
CO_CEO_ROLE_ID = int(os.getenv("CO_CEO"))
CEO_ROLE_ID = int(os.getenv("CEO"))

ACTIVITY_CHANNEL_ID = int(os.getenv("ACTIVIDAD"))
STRIKE_CHANNEL_ID_TEXT = os.getenv("STRIKE_CHANNEL_ID")
STRIKE_CHANNEL_ID = 0
if STRIKE_CHANNEL_ID_TEXT:
    STRIKE_CHANNEL_ID = int(STRIKE_CHANNEL_ID_TEXT)

WEEKLY_ACTIVITY_CHANNEL_ID_TEXT = os.getenv("WEEKLY_ACTIVITY_CHANNEL_ID")
WEEKLY_ACTIVITY_CHANNEL_ID = 0
if WEEKLY_ACTIVITY_CHANNEL_ID_TEXT:
    WEEKLY_ACTIVITY_CHANNEL_ID = int(WEEKLY_ACTIVITY_CHANNEL_ID_TEXT)

MONTHLY_ACTIVITY_CHANNEL_ID_TEXT = os.getenv("MONTHLY_ACTIVITY_CHANNEL_ID")
MONTHLY_ACTIVITY_CHANNEL_ID = 0
if MONTHLY_ACTIVITY_CHANNEL_ID_TEXT:
    MONTHLY_ACTIVITY_CHANNEL_ID = int(MONTHLY_ACTIVITY_CHANNEL_ID_TEXT)
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID"))
SS_TICKET_CATEGORY_ID = int(os.getenv("SS_TICKET_CATEGORY_ID"))
BYPASS_TICKET_CATEGORY_ID_TEXT = os.getenv("BYPASS_TICKET_CATEGORY_ID")
BYPASS_TICKET_CATEGORY_ID = 0
if BYPASS_TICKET_CATEGORY_ID_TEXT:
    BYPASS_TICKET_CATEGORY_ID = int(BYPASS_TICKET_CATEGORY_ID_TEXT)
SS_GUIDE_CHANNEL_ID = int(os.getenv("SS_GUIDE_CHANNEL_ID"))

BYPASS_CHANNEL_ID_TEXT = os.getenv("BYPASS_CHANNEL_ID")
BYPASS_CHANNEL_ID = 0
if BYPASS_CHANNEL_ID_TEXT:
    BYPASS_CHANNEL_ID = int(BYPASS_CHANNEL_ID_TEXT)

RESULT_CHANNEL_ID_TEXT = os.getenv("RESULT_CHANNEL_ID")
RESULT_CHANNEL_ID = 0
if RESULT_CHANNEL_ID_TEXT:
    RESULT_CHANNEL_ID = int(RESULT_CHANNEL_ID_TEXT)

SS_RESULT_DISCORD_PUBLIC_TEXT = os.getenv("SS_RESULT_DISCORD_PUBLIC")
SS_RESULT_DISCORD_PUBLIC = 0
if SS_RESULT_DISCORD_PUBLIC_TEXT:
    SS_RESULT_DISCORD_PUBLIC = int(SS_RESULT_DISCORD_PUBLIC_TEXT)

BYPASS_RESULT_CHANNEL_ID_TEXT = os.getenv("BYPASS_RESULT_CHANNEL_ID")
BYPASS_RESULT_CHANNEL_ID = 0
if BYPASS_RESULT_CHANNEL_ID_TEXT:
    BYPASS_RESULT_CHANNEL_ID = int(BYPASS_RESULT_CHANNEL_ID_TEXT)

BOOSTER_ROLE_ID_TEXT = os.getenv("BOOSTER_ROLE_ID")
BOOSTER_ROLE_ID = 0
if BOOSTER_ROLE_ID_TEXT:
    BOOSTER_ROLE_ID = int(BOOSTER_ROLE_ID_TEXT)

BOOSTER_COOLDOWN_TEXT = os.getenv("BOOSTER_COOLDOWN", "3d")

STAFF_MONTH_ROLE_ID_TEXT = os.getenv("STAFF_MONTH_ROLE_ID")
STAFF_MONTH_ROLE_ID = 0
if STAFF_MONTH_ROLE_ID_TEXT:
    STAFF_MONTH_ROLE_ID = int(STAFF_MONTH_ROLE_ID_TEXT)

STAFF_MONTH_COOLDOWN_TEXT = os.getenv("STAFF_MONTH_COOLDOWN", "4d")

VIP_ROLE_ID_TEXT = os.getenv("VIP_ROLE_ID")
VIP_ROLE_ID = 0
if VIP_ROLE_ID_TEXT:
    VIP_ROLE_ID = int(VIP_ROLE_ID_TEXT)

VIP_COOLDOWN_TEXT = os.getenv("VIP_COOLDOWN", "5d")

TEST_COOLDOWN_TEXT = os.getenv("TEST_COOLDOWN", "7d")

GUILD_ID = int(os.getenv("GUILD_ID"))
STAFF_GUILD_ID = int(os.getenv("STAFF_GUILD_ID"))
TRANSCRIPT_CHANNEL_ID = int(os.getenv("TRANSCRIPT_CHANNEL_ID"))

ACTIVITY_HOUR_TEXT = os.getenv("ACTIVIDAD_HORA")
ACTIVITY_HOUR_PARTS = ACTIVITY_HOUR_TEXT.split(":")
ACTIVITY_HOUR = int(ACTIVITY_HOUR_PARTS[0])
ACTIVITY_MINUTE = int(ACTIVITY_HOUR_PARTS[1])

POINTS_BASIC = int(os.getenv("POINTS_BASIC"))
POINTS_MEDIUM = int(os.getenv("POINTS_MEDIUM"))
POINTS_ADVANCED = int(os.getenv("POINTS_ADVANCED"))
POINTS_BYPASS = int(os.getenv("POINTS_BYPASS", "0"))

REMINDER_MESSAGE = os.getenv("REMINDER_MESSAGE")
REMINDER_THUMBNAIL = os.getenv("REMINDER_THUMBNAIL")

STAFF_ROLE_IDS = [
    STAFF_ROLE_ID,
    ADMIN_ROLE_ID,
    HEAD_ADMIN_ROLE_ID,
    CO_CEO_ROLE_ID,
    CEO_ROLE_ID,
]

ADMIN_ROLE_IDS = [
    ADMIN_ROLE_ID,
    HEAD_ADMIN_ROLE_ID,
    CO_CEO_ROLE_ID,
    CEO_ROLE_ID,
]

POINTS_ROLE_IDS = [
    CO_CEO_ROLE_ID,
    CEO_ROLE_ID,
    ADMIN_ROLE_ID,
]

HEAD_ADMIN_ROLE_IDS = [
    HEAD_ADMIN_ROLE_ID,
    CO_CEO_ROLE_ID,
    CEO_ROLE_ID,
]

RECOGNITION_CHANNEL_ID = int(os.getenv("RECOGNITION_CHANNEL_ID"))
RECOGNITION_WEEK_ROLE_ID = int(os.getenv("RECOGNITION_WEEK_ROLE_ID"))
RECOGNITION_MONTH_ROLE_ID = int(os.getenv("RECOGNITION_MONTH_ROLE_ID"))

LOA_CHANNEL_ID = int(os.getenv("LOA_CHANNEL_ID"))
LOA_ROLE_ID = int(os.getenv("LOA_ROLE_ID"))
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
LOA_IMAGE = os.path.join(PROJECT_ROOT, os.getenv("LOA_IMAGE"))


def optional_id(name):
    text = os.getenv(name)
    if text:
        return int(text)
    return 0


GIVEAWAY_CLAIM_MESSAGE = os.getenv(
    "GIVEAWAY_CLAIM_MESSAGE",
    "Abrir ticket.",
)

AUTOROLE_LANGUAGES = [
    {
        "key": "es",
        "label": "Español",
        "emoji": "🇪🇸",
        "env": "AUTOROLE_LANG_ES",
        "role_id": optional_id("AUTOROLE_LANG_ES"),
    },
    {
        "key": "en",
        "label": "English",
        "emoji": "🇺🇸",
        "env": "AUTOROLE_LANG_EN",
        "role_id": optional_id("AUTOROLE_LANG_EN"),
    },
]

AUTOROLE_PINGS = [
    {
        "key": "promo",
        "label": "Promo",
        "emoji": "📢",
        "description": "Promociones",
        "env": "AUTOROLE_PING_PROMO",
        "role_id": optional_id("AUTOROLE_PING_PROMO"),
    },
    {
        "key": "giveaways",
        "label": "Giveaways",
        "emoji": "🎉",
        "description": "Giveaways nuevos",
        "env": "AUTOROLE_PING_GIVEAWAYS",
        "role_id": optional_id("AUTOROLE_PING_GIVEAWAYS"),
    },
    {
        "key": "partnerships",
        "label": "Partnerships",
        "emoji": "🤝",
        "description": "Alianzas con otros servidores",
        "env": "AUTOROLE_PING_PARTNERSHIPS",
        "role_id": optional_id("AUTOROLE_PING_PARTNERSHIPS"),
    },
    {
        "key": "randoms",
        "label": "Randoms",
        "emoji": "🎲",
        "description": "Avisos random de la comunidad",
        "env": "AUTOROLE_PING_RANDOMS",
        "role_id": optional_id("AUTOROLE_PING_RANDOMS"),
    },
    {
        "key": "actualizaciones",
        "label": "Actualizaciones",
        "emoji": "🔔",
        "description": "Novedades y cambios del servidor",
        "env": "AUTOROLE_PING_ACTUALIZACIONES",
        "role_id": optional_id("AUTOROLE_PING_ACTUALIZACIONES"),
    },
]

GIVEAWAY_PING_ROLE_ID = optional_id("AUTOROLE_PING_GIVEAWAYS")

DEVELOPER_ROLE_ID = optional_id("DEVELOPER")
STAFF_DEVELOPER_ROLE_ID = optional_id("STAFF_DEVELOPER")

STAFF_APPLY_REVIEW_CHANNEL_ID = optional_id("STAFF_APPLY_REVIEW_CHANNEL_ID")
INTERVIEW_TEAM_ROLE_ID = optional_id("INTERVIEW_TEAM_ROLE_ID")
STAFF_APPLY_COOLDOWN_TEXT = os.getenv("STAFF_APPLY_COOLDOWN", "7d")
STAFF_APPLY_NOTIFY_DENIED = os.getenv("STAFF_APPLY_NOTIFY_DENIED", "false").strip().lower() == "true"
