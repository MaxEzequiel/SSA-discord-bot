import random

import discord

ACTIVE_COLOR = 0xF1C40F
ENDED_COLOR = 0x95A5A6
CANCELLED_COLOR = 0xE74C3C
WINNER_COLOR = 0x2ECC71

JOIN_PREFIX = "giveaway_join_"
LEAVE_PREFIX = "giveaway_leave_"

MIN_SECONDS = 60
MAX_SECONDS = 60 * 86400
MAX_WINNERS = 20
REFRESH_DELAY = 5

STATUS_TITLES = {
    "activo": "🎉 GIVEAWAY",
    "finalizado": "🏁 GIVEAWAY FINALIZADO",
    "cancelado": "🚫 GIVEAWAY CANCELADO",
}

STATUS_COLORS = {
    "activo": ACTIVE_COLOR,
    "finalizado": ENDED_COLOR,
    "cancelado": CANCELLED_COLOR,
}


def timestamp(value, style):
    return "<t:" + str(value) + ":" + style + ">"


def format_mentions(user_ids):
    parts = []
    for user_id in user_ids:
        parts.append("<@" + str(user_id) + ">")
    return ", ".join(parts)


def get_jump_url(giveaway):
    if giveaway["message_id"] is None:
        return None
    return (
        "https://discord.com/channels/"
        + str(giveaway["guild_id"]) + "/"
        + str(giveaway["channel_id"]) + "/"
        + str(giveaway["message_id"])
    )


def build_header(guild, giveaway):
    text = "## " + STATUS_TITLES[giveaway["status"]] + "\n### 🎁 " + giveaway["prize"]
    if giveaway["description"]:
        text = text + "\n" + giveaway["description"]
    if guild is not None and guild.icon is not None:
        return discord.ui.Section(
            discord.ui.TextDisplay(text),
            accessory=discord.ui.Thumbnail(guild.icon.url),
        )
    return discord.ui.TextDisplay(text)


def build_details(giveaway, entries_count, winner_ids):
    host = "<@" + str(giveaway["host_id"]) + ">"
    status = giveaway["status"]
    if status == "activo":
        lines = [
            "**Termina:** " + timestamp(giveaway["end_at"], "R") + " · " + timestamp(giveaway["end_at"], "f"),
            "**Ganadores:** " + str(giveaway["winners_count"]),
            "**Organiza:** " + host,
            "**Participantes:** " + str(entries_count),
        ]
        return "\n".join(lines)
    if status == "finalizado":
        winners_text = "Nadie participó 😔"
        if len(winner_ids) > 0:
            winners_text = format_mentions(winner_ids)
        lines = [
            "**Ganadores:** " + winners_text,
            "**Terminó:** " + timestamp(giveaway["end_at"], "R"),
            "**Organiza:** " + host,
            "**Participantes:** " + str(entries_count),
        ]
        return "\n".join(lines)
    lines = [
        "Este giveaway fue cancelado por el staff y no tiene ganadores.",
        "**Organiza:** " + host,
        "**Participantes:** " + str(entries_count),
    ]
    return "\n".join(lines)


def build_join_button(giveaway):
    status = giveaway["status"]
    custom_id = JOIN_PREFIX + str(giveaway["id"])
    if status == "activo":
        return discord.ui.Button(
            style=discord.ButtonStyle.success,
            label="Participar",
            emoji="🎉",
            custom_id=custom_id,
        )
    label = "Finalizado"
    emoji = "🏁"
    if status == "cancelado":
        label = "Cancelado"
        emoji = "🚫"
    return discord.ui.Button(
        style=discord.ButtonStyle.secondary,
        label=label,
        emoji=emoji,
        custom_id=custom_id,
        disabled=True,
    )


def build_footer(giveaway):
    text = "-# Giveaway #" + str(giveaway["id"])
    if giveaway["status"] == "activo":
        text = text + " · Tocá Participar para entrar"
    return text


def build_giveaway_view(giveaway, guild, entries_count, winner_ids, ping_role_id=0):
    view = discord.ui.LayoutView(timeout=None)
    if ping_role_id != 0:
        view.add_item(discord.ui.TextDisplay("<@&" + str(ping_role_id) + ">"))
    container = discord.ui.Container(accent_colour=STATUS_COLORS[giveaway["status"]])
    container.add_item(build_header(guild, giveaway))
    container.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.large))
    container.add_item(discord.ui.TextDisplay(build_details(giveaway, entries_count, winner_ids)))
    if giveaway["image_name"]:
        container.add_item(
            discord.ui.MediaGallery(discord.MediaGalleryItem("attachment://" + giveaway["image_name"]))
        )
    container.add_item(discord.ui.Separator())
    container.add_item(discord.ui.ActionRow(build_join_button(giveaway)))
    container.add_item(discord.ui.TextDisplay(build_footer(giveaway)))
    view.add_item(container)
    return view


def build_winners_view(giveaway, winner_ids, claim_message, reroll):
    view = discord.ui.LayoutView(timeout=None)
    if len(winner_ids) == 0:
        container = discord.ui.Container(accent_colour=ENDED_COLOR)
        container.add_item(
            discord.ui.TextDisplay(
                "## 😔 Sin ganadores\n"
                "El giveaway de **" + giveaway["prize"] + "** terminó sin participantes válidos."
            )
        )
    else:
        container = discord.ui.Container(accent_colour=WINNER_COLOR)
        if reroll:
            title = "## Nuevo ganador"
            if len(winner_ids) > 1:
                title = "## Nuevos ganadores"
        else:
            title = "## Tenemos ganador"
            if len(winner_ids) > 1:
                title = "## Tenemos ganadores"
        verb = "Ganaste"
        if len(winner_ids) > 1:
            verb = "Ganaron"
        container.add_item(
            discord.ui.TextDisplay(
                title + "\n"
                "¡Felicidades " + format_mentions(winner_ids) + "! "
                + verb + " **" + giveaway["prize"] + "**."
            )
        )
        container.add_item(discord.ui.Separator())
        container.add_item(discord.ui.TextDisplay("🎫 " + claim_message))
    jump_url = get_jump_url(giveaway)
    if jump_url is not None:
        container.add_item(
            discord.ui.ActionRow(
                discord.ui.Button(style=discord.ButtonStyle.link, label="Ir al giveaway", url=jump_url)
            )
        )
    container.add_item(discord.ui.TextDisplay("-# Giveaway #" + str(giveaway["id"])))
    view.add_item(container)
    return view


def build_leave_view(giveaway_id):
    view = discord.ui.View(timeout=300)
    view.add_item(
        discord.ui.Button(
            style=discord.ButtonStyle.danger,
            label="Salir del giveaway",
            custom_id=LEAVE_PREFIX + str(giveaway_id),
        )
    )
    return view


def pick_winners(guild, entries, excluded, amount):
    pool = []
    for user_id in entries:
        if user_id in excluded:
            continue
        if guild is not None and guild.get_member(user_id) is None:
            continue
        pool.append(user_id)
    if amount > len(pool):
        amount = len(pool)
    return random.SystemRandom().sample(pool, amount)
