import discord

import config

PANEL_COLOR = 0x5865F2

PREFIX = "autorole_"
LANGUAGE_PREFIX = "autorole_lang_"
PING_PREFIX = "autorole_ping_"

DEFAULT_LANGUAGE = "es"

TEXTS = {
    "es": {
        "added": "Ahora tenés el rol {rol}.",
        "removed": "Ya no tenés el rol {rol}.",
        "language_set": "Tu idioma ahora es {rol}.",
        "language_removed": "Quitaste tu idioma ({rol}).",
        "pings_now": "Tus pings: {lista}",
        "no_pings": "No tenés ningún ping activo.",
        "missing": "Este rol todavía no está configurado. Avisale al staff.",
        "forbidden": "No pude cambiar tus roles. Avisale al staff que el rol del bot tiene que estar por encima de los autoroles.",
    },
    "en": {
        "added": "You now have the {rol} role.",
        "removed": "You no longer have the {rol} role.",
        "language_set": "Your language is now {rol}.",
        "language_removed": "You removed your language ({rol}).",
        "pings_now": "Your pings: {lista}",
        "no_pings": "You have no active pings.",
        "missing": "This role is not set up yet. Let the staff know.",
        "forbidden": "I couldn't change your roles. Let the staff know the bot's role must be above the autoroles.",
    },
}


def get_text(language, name):
    texts = TEXTS.get(language, TEXTS[DEFAULT_LANGUAGE])
    return texts[name]


def find_option(options, key):
    for option in options:
        if option["key"] == key:
            return option
    return None


def get_option_role(guild, option):
    if option["role_id"] == 0:
        return None
    return guild.get_role(option["role_id"])


def get_member_language(member):
    for option in config.AUTOROLE_LANGUAGES:
        if option["role_id"] != 0 and member.get_role(option["role_id"]) is not None:
            return option["key"]
    return DEFAULT_LANGUAGE


def get_missing_roles(guild, options):
    missing = []
    for option in options:
        if get_option_role(guild, option) is None:
            missing.append(option["env"])
    return missing


def build_button_rows(options, prefix):
    rows = []
    buttons = []
    for option in options:
        buttons.append(
            discord.ui.Button(
                style=discord.ButtonStyle.secondary,
                label=option["label"],
                emoji=option["emoji"],
                custom_id=prefix + option["key"],
            )
        )
    for start in range(0, len(buttons), 5):
        rows.append(discord.ui.ActionRow(*buttons[start:start + 5]))
    return rows


def build_language_panel():
    view = discord.ui.LayoutView(timeout=None)
    container = discord.ui.Container(accent_colour=PANEL_COLOR)
    container.add_item(
        discord.ui.TextDisplay(
            "## Idioma · Language\n"
            "Elegí tu idioma para ver los canales que te corresponden.\n"
            "-# Choose your language to see the channels made for you."
        )
    )
    container.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.large))
    for row in build_button_rows(config.AUTOROLE_LANGUAGES, LANGUAGE_PREFIX):
        container.add_item(row)
    container.add_item(
        discord.ui.TextDisplay(
            "-# Podés tener un solo idioma: elegir otro reemplaza al anterior y tocar el tuyo lo quita.\n"
            "-# You can only have one language: picking another replaces it, tapping yours removes it."
        )
    )
    view.add_item(container)
    return view


def build_pings_panel():
    view = discord.ui.LayoutView(timeout=None)
    container = discord.ui.Container(accent_colour=PANEL_COLOR)
    container.add_item(
        discord.ui.TextDisplay(
            "## Pings\n"
            "Elegí de qué querés que te avisemos. Tocá un botón para activarlo y otra vez para quitarlo.\n"
            "-# Pick what you want to be pinged for. Tap a button to turn it on, tap it again to turn it off."
        )
    )
    container.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.large))
    lines = []
    for option in config.AUTOROLE_PINGS:
        lines.append(option["emoji"] + " **" + option["label"] + "** — " + option["description"])
    container.add_item(discord.ui.TextDisplay("\n".join(lines)))
    for row in build_button_rows(config.AUTOROLE_PINGS, PING_PREFIX):
        container.add_item(row)
    view.add_item(container)
    return view


def build_pings_summary(language, role_ids):
    names = []
    for option in config.AUTOROLE_PINGS:
        if option["role_id"] != 0 and option["role_id"] in role_ids:
            names.append(option["emoji"] + " " + option["label"])
    if len(names) == 0:
        return get_text(language, "no_pings")
    return get_text(language, "pings_now").replace("{lista}", ", ".join(names))


async def reply(interaction, text):
    await interaction.response.send_message(text, ephemeral=True)


async def toggle_language(interaction, key):
    member = interaction.user
    guild = interaction.guild
    language = get_member_language(member)
    option = find_option(config.AUTOROLE_LANGUAGES, key)
    if option is None:
        await reply(interaction, get_text(language, "missing"))
        return
    role = get_option_role(guild, option)
    if role is None:
        await reply(interaction, get_text(language, "missing"))
        return
    if member.get_role(role.id) is not None:
        try:
            await member.remove_roles(role, reason="Autoroles: idioma quitado")
        except discord.Forbidden:
            await reply(interaction, get_text(language, "forbidden"))
            return
        await reply(interaction, get_text(language, "language_removed").replace("{rol}", role.mention))
        return
    others = []
    for other in config.AUTOROLE_LANGUAGES:
        if other["key"] == key:
            continue
        other_role = get_option_role(guild, other)
        if other_role is not None and member.get_role(other_role.id) is not None:
            others.append(other_role)
    try:
        if len(others) > 0:
            await member.remove_roles(*others, reason="Autoroles: cambio de idioma")
        await member.add_roles(role, reason="Autoroles: idioma elegido")
    except discord.Forbidden:
        await reply(interaction, get_text(language, "forbidden"))
        return
    await reply(interaction, get_text(key, "language_set").replace("{rol}", role.mention))


async def toggle_ping(interaction, key):
    member = interaction.user
    guild = interaction.guild
    language = get_member_language(member)
    option = find_option(config.AUTOROLE_PINGS, key)
    if option is None:
        await reply(interaction, get_text(language, "missing"))
        return
    role = get_option_role(guild, option)
    if role is None:
        await reply(interaction, get_text(language, "missing"))
        return
    role_ids = set()
    for member_role in member.roles:
        role_ids.add(member_role.id)
    try:
        if role.id in role_ids:
            await member.remove_roles(role, reason="Autoroles: ping quitado")
            role_ids.discard(role.id)
            text = get_text(language, "removed").replace("{rol}", role.mention)
        else:
            await member.add_roles(role, reason="Autoroles: ping elegido")
            role_ids.add(role.id)
            text = get_text(language, "added").replace("{rol}", role.mention)
    except discord.Forbidden:
        await reply(interaction, get_text(language, "forbidden"))
        return
    await reply(interaction, text + "\n" + build_pings_summary(language, role_ids))


async def handle_button(interaction, custom_id):
    if interaction.guild is None:
        return
    if custom_id.startswith(LANGUAGE_PREFIX):
        await toggle_language(interaction, custom_id[len(LANGUAGE_PREFIX):])
        return
    if custom_id.startswith(PING_PREFIX):
        await toggle_ping(interaction, custom_id[len(PING_PREFIX):])
