import asyncio
import json
import re
import secrets
import time
import traceback

import discord

import config
import database

PREFIX = "staffapply_"
START_ID = "staffapply_start"
BEGIN_PREFIX = "staffapply_begin_"
CANCEL_PREFIX = "staffapply_cancel_"
PICK_PREFIX = "staffapply_pick_"
CHOICE_PREFIX = "staffapply_choice_"
SKIP_PREFIX = "staffapply_skip_"
ACCEPT_PREFIX = "staffapply_accept_"
DENY_PREFIX = "staffapply_deny_"

PANEL_COLOR = 0x5865F2
QUESTION_COLOR = 0x5865F2
ANSWERED_COLOR = 0x2ECC71
SKIPPED_COLOR = 0x95A5A6
TIMEOUT_COLOR = 0xE67E22
CANCELLED_COLOR = 0xE74C3C
PENDING_COLOR = 0xF1C40F
ACCEPTED_COLOR = 0x2ECC71
DENIED_COLOR = 0xE74C3C
TEST_COLOR = 0x95A5A6

START_TIMEOUT = 600
DEFAULT_TIME_LIMIT = 300
MIN_TIME_LIMIT = 15
MAX_TIME_LIMIT = 3600
MAX_QUESTION_LENGTH = 1000
MAX_OPTIONS = 25
MAX_OPTION_LENGTH = 100
MAX_OPTIONS_TEXT = 1600
MAX_SCALE_VALUES = 11
MAX_ANSWER_LENGTH = 4000
MAX_PANEL_LENGTH = 3500
DM_ANSWER_LIMIT = 2500
REVIEW_ANSWER_LIMIT = 2000
REVIEW_TEXT_BUDGET = 3500
MAX_BLOCKS_PER_MESSAGE = 12
LIST_CHUNK_LENGTH = 1900

PANEL_TEXT_KEY = "panel_text"
PANEL_CHANNEL_KEY = "panel_channel_id"
PANEL_MESSAGE_KEY = "panel_message_id"

OPTION_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXY"

TRUE_FALSE = {
    "v": "Verdadero",
    "f": "Falso",
}

KINDS = {
    "desarrollo": {"label": "Desarrollo", "emoji": "✍️", "mode": "text"},
    "numero": {"label": "Número", "emoji": "🔢", "mode": "number"},
    "opcion": {"label": "Opción única", "emoji": "🔘", "mode": "select"},
    "multiple": {"label": "Selección múltiple", "emoji": "☑️", "mode": "multiselect"},
    "vf": {"label": "Verdadero o falso", "emoji": "⚖️", "mode": "truefalse"},
    "escala": {"label": "Escala", "emoji": "📊", "mode": "scale"},
}

MODE_HINTS = {
    "text": "Respondé con **un solo mensaje** acá abajo.",
    "number": "Respondé con **un número** acá abajo.",
    "select": "Elegí **una** opción en el menú.",
    "multiselect": "Elegí **una o varias** opciones en el menú.",
    "truefalse": "Tocá **Verdadero** o **Falso**.",
    "scale": "Tocá un número.",
}

STATE_LABELS = {
    "respondida": "Respondida",
    "salteada": "⏭Salteada",
    "sin_tiempo": "Se terminó el tiempo",
    "cancelada": "Postulación cancelada",
}

STATE_COLORS = {
    "respondida": ANSWERED_COLOR,
    "salteada": SKIPPED_COLOR,
    "sin_tiempo": TIMEOUT_COLOR,
    "cancelada": CANCELLED_COLOR,
}

DEFAULT_PANEL_TEXT = (
    "## Postulación al Staff\n"
    "**REQUISITOS PARA SER STAFF**\n"
    "Los siguientes criterios son los que cumple el tipo de gente que buscamos. "
    "Cumplir con estos criterios esencial para que puedas ingresar al Staff de ScreenShare Alliance.\n"
    " 1. Tener conocimiento sobre SS.\n"
    " 2. Contar con una computadora decente (En ella los usuarios realizarán su SS).\n"
    " 3. Contar con cierta disponibilidad.\n"
    " 4. Saber comunicarse en español.\n"
    "\n"
    "**REGLAS PARA RESPONDER**\n"
    " 1. Si incumples cualquiera de las reglas presentadas a continuación tu aplicación al Staff será rechazada inmediatamente.\n"
    " 2. Responde con tus propios conocimientos. (No usar IA / Ayuda externa)\n"
    " 3. Si no sabes algo no lo respondas, hacerlo mal te quita credibilidad.\n"
    " 4. No envíes más de un formulario por semana. Si no recibiste respuesta en un lapso de tres días tu aplicación fue rechazada.\n"
    "\n"
    "**CRITERIOS**\n"
    "Cuando revisemos tu formulario, tomaremos en cuenta los siguientes puntos para tu puntaje total y decidir si pasas:\n"
    " 1. Calidad de respuesta.\n"
    " 2. Lógica demostrada para SS.\n"
    " 3. Bases claras.\n"
    " 4. Redacción clara.\n"
    "\n"
    "-# Formulario oficial de SSA para ingresar al Staff."
)

PANEL_FOOTER = (
    "-# Al tocar el botón te llegan las preguntas por MD, de a una y con tiempo límite. "
    "Tené activados los mensajes directos de este servidor."
)

SUBMITTED_TEXT = (
    "## Postulación enviada\n"
    "Recibimos tus respuestas y el staff las va a revisar."
)

SUBMITTED_SILENT_NOTE = "-# Si en 3 días no recibiste respuesta, tu postulación fue rechazada."

SUBMITTED_NOTIFY_NOTE = "-# Te vamos a avisar por acá cuando la revisemos."

ACCEPTED_TEXT = (
    "## Tu postulación fue aceptada\n"
    "Tu postulación al staff de **{guild}** pasó la revisión.\n"
    "Esperá a que un miembro de nuestro **Interview Team** se comunique con vos para continuar con el proceso."
)

DENIED_TEXT = (
    "## Tu postulación fue rechazada\n"
    "Gracias por postularte al staff de **{guild}**. Esta vez no avanzamos con tu postulación.\n"
    "-# Podés volver a postularte más adelante desde el panel."
)

TIME_UNITS = {
    "w": 7 * 86400,
    "d": 86400,
    "h": 3600,
    "m": 60,
    "s": 1,
}

bot = None
admin_check = None
sessions = {}


def setup(bot_instance, admin_function):
    global bot, admin_check
    bot = bot_instance
    admin_check = admin_function
    bot.add_listener(handle_message, "on_message")


def now():
    return int(time.time())


def timestamp(value, style):
    return "<t:" + str(value) + ":" + style + ">"


def parse_time(text):
    cleaned = text.lower().replace(" ", "")
    if re.fullmatch(r"(\d+[wdhms])+", cleaned) is None:
        return 0
    total = 0
    for amount, unit in re.findall(r"(\d+)([wdhms])", cleaned):
        total = total + int(amount) * TIME_UNITS[unit]
    return total


def format_time(seconds):
    seconds = int(seconds)
    parts = []
    for unit, suffix in ((86400, "d"), (3600, "h"), (60, "m"), (1, "s")):
        if seconds >= unit:
            amount = seconds // unit
            seconds = seconds - amount * unit
            parts.append(str(amount) + suffix)
    if len(parts) == 0:
        return "0s"
    return " ".join(parts)


def shorten(text, length):
    if len(text) > length:
        return text[: length - 1] + "…"
    return text


def quote(text):
    lines = []
    for line in text.split("\n"):
        lines.append("> " + line)
    return "\n".join(lines)


def quote_limited(text, length):
    return shorten(quote(text), length)


def get_kind(kind):
    if kind in KINDS:
        return KINDS[kind]
    return KINDS["desarrollo"]


def get_mode(kind):
    return get_kind(kind)["mode"]


def get_kind_label(kind):
    info = get_kind(kind)
    return info["emoji"] + " " + info["label"]


def get_main_guild_name():
    guild = bot.get_guild(config.GUILD_ID)
    if guild is None:
        return "ScreenShare Alliance"
    return guild.name


def get_review_channel():
    if config.STAFF_APPLY_REVIEW_CHANNEL_ID == 0:
        return None
    return bot.get_channel(config.STAFF_APPLY_REVIEW_CHANNEL_ID)


def get_cooldown_seconds():
    return parse_time(config.STAFF_APPLY_COOLDOWN_TEXT)


def get_cooldown_left(user_id):
    seconds = get_cooldown_seconds()
    if seconds <= 0:
        return 0
    last_at = database.get_last_staff_application_time(user_id)
    if last_at is None:
        return 0
    left = last_at + seconds - now()
    if left < 0:
        return 0
    return left


def can_review(user):
    if admin_check(user):
        return True
    role_id = config.INTERVIEW_TEAM_ROLE_ID
    if role_id == 0:
        return False
    for guild_id in (config.GUILD_ID, config.STAFF_GUILD_ID):
        guild = bot.get_guild(guild_id)
        if guild is None:
            continue
        member = guild.get_member(user.id)
        if member is not None and member.get_role(role_id) is not None:
            return True
    return False


def question_from_row(row):
    options = []
    if row["options"]:
        options = json.loads(row["options"])
    return {
        "id": row["id"],
        "kind": row["kind"],
        "text": row["text"],
        "options": options,
        "time_limit": row["time_limit"],
    }


def load_questions():
    questions = []
    for row in database.get_apply_questions():
        questions.append(question_from_row(row))
    return questions


def get_question_by_position(position):
    questions = load_questions()
    if position < 1 or position > len(questions):
        return None
    return questions[position - 1]


def get_question_position(question_id):
    for index, question in enumerate(load_questions()):
        if question["id"] == question_id:
            return index + 1
    return 0


def get_scale_values(question):
    low = question["options"][0]
    high = question["options"][1]
    return list(range(low, high + 1))


def format_choices(question, indexes):
    lines = []
    for index in indexes:
        lines.append(OPTION_LETTERS[index] + ") " + question["options"][index])
    return "\n".join(lines)


def format_scale_answer(question, value):
    return str(value) + " (escala del " + str(question["options"][0]) + " al " + str(question["options"][1]) + ")"


def parse_number(text):
    cleaned = text.strip().replace(",", ".")
    if re.fullmatch(r"-?\d+(\.\d+)?", cleaned) is None:
        return None
    return cleaned


def parse_choice_options(text):
    options = []
    for line in text.split("\n"):
        cleaned = line.strip()
        if cleaned != "":
            options.append(cleaned)
    if len(options) < 2:
        return [], "Poné al menos 2 opciones, una por línea."
    if len(options) > MAX_OPTIONS:
        return [], "Puede haber hasta " + str(MAX_OPTIONS) + " opciones."
    for option in options:
        if len(option) > MAX_OPTION_LENGTH:
            return [], (
                "Cada opción puede tener hasta " + str(MAX_OPTION_LENGTH) + " caracteres y «"
                + shorten(option, 40) + "» se pasa."
            )
    return options, None


def parse_scale_range(text):
    match = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*", text)
    if match is None:
        return [], "Escribí el rango como `mínimo-máximo`, por ejemplo `1-10`."
    low = int(match.group(1))
    high = int(match.group(2))
    if high <= low:
        return [], "El máximo de la escala tiene que ser mayor que el mínimo."
    if high - low + 1 > MAX_SCALE_VALUES:
        return [], "La escala puede tener hasta " + str(MAX_SCALE_VALUES) + " valores, por ejemplo `0-10` o `1-5`."
    return [low, high], None


def describe_question(question, position, text_length):
    lines = [
        "`" + str(position) + ".` **" + get_kind_label(question["kind"]) + "**"
        + format_time(question["time_limit"]),
        quote_limited(question["text"], text_length),
    ]
    mode = get_mode(question["kind"])
    if mode == "select" or mode == "multiselect":
        parts = []
        for index, option in enumerate(question["options"]):
            parts.append(OPTION_LETTERS[index] + ") " + option)
        lines.append("-# " + shorten(" · ".join(parts), 400))
    if mode == "scale":
        lines.append("-# Del " + str(question["options"][0]) + " al " + str(question["options"][1]))
    return "\n".join(lines)


async def reply(interaction, text, view=None):
    if interaction.response.is_done():
        if view is None:
            await interaction.followup.send(text, ephemeral=True)
        else:
            await interaction.followup.send(text, view=view, ephemeral=True)
        return
    if view is None:
        await interaction.response.send_message(text, ephemeral=True)
    else:
        await interaction.response.send_message(text, view=view, ephemeral=True)


async def safe_edit(message, view):
    try:
        await message.edit(view=view)
    except discord.HTTPException as error:
        print("No se pudo editar un mensaje de postulación: " + str(error))


def resolve(waiter, state, value):
    if waiter is not None and waiter.done() == False:
        waiter.set_result((state, value))


class ApplySession:
    def __init__(self, user, questions, test):
        self.user_id = user.id
        self.user_name = str(user)
        self.created_at = int(user.created_at.timestamp())
        self.joined_at = None
        guild = bot.get_guild(config.GUILD_ID)
        if guild is not None:
            member = guild.get_member(user.id)
            if member is not None and member.joined_at is not None:
                self.joined_at = int(member.joined_at.timestamp())
        self.questions = questions
        self.test = test
        self.token = secrets.token_hex(4)
        self.index = -1
        self.waiter = None
        self.hinted = False
        self.start_deadline = now() + START_TIMEOUT
        self.started_at = now()
        self.answers = []
        self.channel = None
        self.intro_message = None
        self.task = None

    def new_waiter(self, index):
        self.index = index
        self.hinted = False
        self.waiter = asyncio.get_running_loop().create_future()
        return self.waiter

    def current_question(self):
        if self.index < 0 or self.index >= len(self.questions):
            return None
        return self.questions[self.index]


def build_panel_view():
    view = discord.ui.LayoutView(timeout=None)
    container = discord.ui.Container(accent_colour=PANEL_COLOR)
    container.add_item(discord.ui.TextDisplay(get_panel_text()))
    container.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.large))
    container.add_item(
        discord.ui.ActionRow(
            discord.ui.Button(
                style=discord.ButtonStyle.success,
                label="Postularme",
                custom_id=START_ID,
            )
        )
    )
    container.add_item(discord.ui.TextDisplay(PANEL_FOOTER))
    view.add_item(container)
    return view


def build_notice_view(text, color):
    view = discord.ui.LayoutView(timeout=None)
    container = discord.ui.Container(accent_colour=color)
    container.add_item(discord.ui.TextDisplay(text))
    view.add_item(container)
    return view


def build_intro_view(session, state):
    total_time = 0
    for question in session.questions:
        total_time = total_time + question["time_limit"]
    title = "##Postulación al Staff · " + get_main_guild_name()
    if session.test:
        title = title + " (prueba)"
    count = len(session.questions)
    count_text = str(count) + " preguntas"
    if count == 1:
        count_text = "1 pregunta"
    lines = [
        title,
        "Vas a responder **" + count_text + "**, de a una por vez, acá por MD.",
        "- Cada pregunta tiene su **tiempo límite**. Si se termina, pasa a la siguiente y queda sin responder.",
        "- Si no sabés algo, tocá **Saltear**: es mejor dejarla en blanco que responder mal.",
        "- Respondé con tus propios conocimientos, sin IA ni ayuda externa.",
        "- En las preguntas de desarrollo respondé con **un solo mensaje**.",
        "- Si cancelás, no se envía nada.",
        "-# Tiempo máximo total: " + format_time(total_time),
    ]
    if session.test:
        lines.append("-# Modo prueba: al terminar te llega acá cómo la vería el staff y no se envía ni se guarda nada.")
    color = QUESTION_COLOR
    footer = None
    if state == "esperando":
        footer = "Tocá **Comenzar** cuando estés listo. Tenés hasta " + timestamp(session.start_deadline, "R") + " para empezar."
    if state == "iniciada":
        footer = "-# Postulación iniciada."
        color = ANSWERED_COLOR
    if state == "vencida":
        footer = "-# No empezaste a tiempo. Podés volver a intentarlo desde el panel."
        color = SKIPPED_COLOR
    if state == "cancelada":
        footer = "-# Cancelaste la postulación. Podés volver a empezar desde el panel cuando quieras."
        color = CANCELLED_COLOR
    timeout = None
    if state == "esperando":
        timeout = START_TIMEOUT + 60
    view = discord.ui.LayoutView(timeout=timeout)
    container = discord.ui.Container(accent_colour=color)
    container.add_item(discord.ui.TextDisplay("\n".join(lines)))
    container.add_item(discord.ui.Separator())
    container.add_item(discord.ui.TextDisplay(footer))
    if state == "esperando":
        container.add_item(
            discord.ui.ActionRow(
                discord.ui.Button(
                    style=discord.ButtonStyle.success,
                    label="Comenzar",
                    custom_id=BEGIN_PREFIX + session.token,
                ),
                discord.ui.Button(
                    style=discord.ButtonStyle.secondary,
                    label="Cancelar",
                    custom_id=CANCEL_PREFIX + session.token,
                ),
            )
        )
    view.add_item(container)
    return view


def build_question_header(session, index):
    return "### Pregunta " + str(index + 1) + " de " + str(len(session.questions))


def build_question_controls(session, index, question):
    mode = get_mode(question["kind"])
    key = session.token + "_" + str(index)
    rows = []
    if mode == "select" or mode == "multiselect":
        options = []
        for option_index, option in enumerate(question["options"]):
            options.append(
                discord.SelectOption(
                    label=shorten(OPTION_LETTERS[option_index] + ") " + option, 100),
                    value=str(option_index),
                )
            )
        max_values = 1
        placeholder = "Elegí una opción"
        if mode == "multiselect":
            max_values = len(options)
            placeholder = "Elegí una o varias opciones"
        rows.append(
            discord.ui.ActionRow(
                discord.ui.Select(
                    custom_id=PICK_PREFIX + key,
                    placeholder=placeholder,
                    min_values=1,
                    max_values=max_values,
                    options=options,
                )
            )
        )
    if mode == "truefalse":
        rows.append(
            discord.ui.ActionRow(
                discord.ui.Button(
                    style=discord.ButtonStyle.primary,
                    label=TRUE_FALSE["v"],
                    custom_id=CHOICE_PREFIX + key + "_v",
                ),
                discord.ui.Button(
                    style=discord.ButtonStyle.primary,
                    label=TRUE_FALSE["f"],
                    custom_id=CHOICE_PREFIX + key + "_f",
                ),
            )
        )
    if mode == "scale":
        buttons = []
        for value in get_scale_values(question):
            buttons.append(
                discord.ui.Button(
                    style=discord.ButtonStyle.primary,
                    label=str(value),
                    custom_id=CHOICE_PREFIX + key + "_" + str(value),
                )
            )
        for start in range(0, len(buttons), 5):
            rows.append(discord.ui.ActionRow(*buttons[start:start + 5]))
    rows.append(
        discord.ui.ActionRow(
            discord.ui.Button(
                style=discord.ButtonStyle.secondary,
                label="Saltear",
                custom_id=SKIP_PREFIX + key,
            ),
            discord.ui.Button(
                style=discord.ButtonStyle.danger,
                label="Cancelar postulación",
                custom_id=CANCEL_PREFIX + session.token,
            ),
        )
    )
    return rows


def build_question_view(session, index, deadline):
    question = session.questions[index]
    mode = get_mode(question["kind"])
    lines = [build_question_header(session, index), question["text"]]
    if mode == "select" or mode == "multiselect":
        options = []
        for option_index, option in enumerate(question["options"]):
            options.append("**" + OPTION_LETTERS[option_index] + ")** " + option)
        lines.append("")
        lines.append("\n".join(options))
    lines.append("")
    lines.append("-# " + get_kind_label(question["kind"]) + " · " + MODE_HINTS[mode])
    lines.append("Tiempo: **" + format_time(question["time_limit"]) + "** · termina " + timestamp(deadline, "R"))
    view = discord.ui.LayoutView(timeout=question["time_limit"] + 60)
    container = discord.ui.Container(accent_colour=QUESTION_COLOR)
    container.add_item(discord.ui.TextDisplay("\n".join(lines)))
    container.add_item(discord.ui.Separator())
    for row in build_question_controls(session, index, question):
        container.add_item(row)
    view.add_item(container)
    return view


def build_question_result_view(session, index, state, answer):
    question = session.questions[index]
    lines = [
        build_question_header(session, index) + " · " + STATE_LABELS[state],
        question["text"],
    ]
    if state == "respondida" and answer is not None:
        lines.append("")
        lines.append(quote_limited(answer, DM_ANSWER_LIMIT))
    view = discord.ui.LayoutView(timeout=None)
    container = discord.ui.Container(accent_colour=STATE_COLORS[state])
    container.add_item(discord.ui.TextDisplay("\n".join(lines)))
    view.add_item(container)
    return view


def count_states(answers):
    counts = {"respondida": 0, "salteada": 0, "sin_tiempo": 0}
    for item in answers:
        if item["state"] in counts:
            counts[item["state"]] = counts[item["state"]] + 1
    return counts


def build_review_header(application_id, data):
    user = data["user"]
    title = "## Postulación al Staff"
    if application_id != 0:
        title = title + " #" + str(application_id)
    joined_text = "No está en el servidor"
    if user["joined_at"] is not None:
        joined_text = timestamp(user["joined_at"], "R")
    counts = count_states(data["answers"])
    lines = [
        title,
        "**Usuario:** <@" + str(user["id"]) + "> · `" + user["name"] + "` · `" + str(user["id"]) + "`",
        "**Cuenta creada:** " + timestamp(user["created_at"], "R"),
        "**En el servidor desde:** " + joined_text,
        "**Enviada:** " + timestamp(data["submitted_at"], "f")
        + " · **Duración:** " + format_time(data["submitted_at"] - data["started_at"]),
        "**Respondidas:** " + str(counts["respondida"])
        + " · **Salteadas:** " + str(counts["salteada"])
        + " · **Sin tiempo:** " + str(counts["sin_tiempo"]),
    ]
    return "\n".join(lines)


def build_review_block(position, item):
    lines = ["**" + str(position) + ".** " + item["question"]]
    kind_label = get_kind_label(item["kind"])
    if item["state"] == "respondida":
        lines.append(quote_limited(item["answer"], REVIEW_ANSWER_LIMIT))
        lines.append("-# " + kind_label + " - respondida en " + format_time(item["seconds"]))
    if item["state"] == "salteada":
        lines.append("-# " + kind_label + " - Salteada")
    if item["state"] == "sin_tiempo":
        lines.append("-# " + kind_label + " - Sin responder, se terminó el tiempo (" + format_time(item["time_limit"]) + ")")
    return "\n".join(lines)


def split_review_pages(header, blocks):
    pages = [[]]
    used = len(header)
    for block in blocks:
        page = pages[-1]
        too_long = used + len(block) > REVIEW_TEXT_BUDGET
        too_many = len(page) >= MAX_BLOCKS_PER_MESSAGE
        if (too_long or too_many) and (len(page) > 0 or len(pages) == 1):
            pages.append([])
            used = 0
            page = pages[-1]
        page.append(block)
        used = used + len(block)
    return pages


def build_review_status(application_id, status, decided_by, decided_at, note):
    if status == "prueba":
        return "-# Modo prueba: así le llegaría al staff. No se envió ni se guardó nada."
    if status == "pendiente":
        return "-# Pendiente de revisión · Postulación #" + str(application_id)
    text = "**Aceptada**"
    if status == "denegada":
        text = "**Denegada**"
    text = text + " por <@" + str(decided_by) + "> · " + timestamp(decided_at, "R")
    if note is not None:
        text = text + "\n-# " + note
    return text


def build_review_views(application_id, data, status, decided_by=None, decided_at=None, note=None):
    color = PENDING_COLOR
    if status == "aceptada":
        color = ACCEPTED_COLOR
    if status == "denegada":
        color = DENIED_COLOR
    if status == "prueba":
        color = TEST_COLOR
    header = build_review_header(application_id, data)
    blocks = []
    for index, item in enumerate(data["answers"]):
        blocks.append(build_review_block(index + 1, item))
    pages = split_review_pages(header, blocks)
    views = []
    for page_index, page in enumerate(pages):
        view = discord.ui.LayoutView(timeout=None)
        container = discord.ui.Container(accent_colour=color)
        if page_index == 0:
            container.add_item(discord.ui.TextDisplay(header))
        else:
            label = "-# Continuación (" + str(page_index + 1) + "/" + str(len(pages)) + ")"
            if application_id != 0:
                label = "-# Postulación #" + str(application_id) + " · continuación (" + str(page_index + 1) + "/" + str(len(pages)) + ")"
            container.add_item(discord.ui.TextDisplay(label))
        for block in page:
            container.add_item(discord.ui.Separator())
            container.add_item(discord.ui.TextDisplay(block))
        if page_index == len(pages) - 1:
            container.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.large))
            if status == "pendiente":
                container.add_item(
                    discord.ui.ActionRow(
                        discord.ui.Button(
                            style=discord.ButtonStyle.success,
                            label="Aceptar",
                            custom_id=ACCEPT_PREFIX + str(application_id),
                        ),
                        discord.ui.Button(
                            style=discord.ButtonStyle.danger,
                            label="Denegar",
                            custom_id=DENY_PREFIX + str(application_id),
                        ),
                    )
                )
            container.add_item(
                discord.ui.TextDisplay(build_review_status(application_id, status, decided_by, decided_at, note))
            )
        view.add_item(container)
        views.append(view)
    return views


def get_panel_text():
    text = database.get_staff_apply_setting(PANEL_TEXT_KEY)
    if text is None:
        return DEFAULT_PANEL_TEXT
    return text


async def fetch_panel_message():
    channel_id = database.get_staff_apply_setting(PANEL_CHANNEL_KEY)
    message_id = database.get_staff_apply_setting(PANEL_MESSAGE_KEY)
    if channel_id is None or message_id is None:
        return None
    channel = bot.get_channel(int(channel_id))
    if channel is None:
        return None
    try:
        return await channel.fetch_message(int(message_id))
    except discord.HTTPException:
        return None


async def open_session(interaction, questions, test):
    user = interaction.user
    session = ApplySession(user, questions, test)
    sessions[user.id] = session
    session.new_waiter(-1)
    try:
        await interaction.response.defer(ephemeral=True, thinking=True)
    except discord.HTTPException:
        drop_session(session)
        return
    try:
        channel = await user.create_dm()
        message = await channel.send(view=build_intro_view(session, "esperando"))
    except discord.HTTPException:
        drop_session(session)
        await reply(
            interaction,
            "No pude mandarte un mensaje directo. Activá los MD de este servidor "
            "(clic en el nombre del servidor → Configuración de privacidad → Mensajes directos) y volvé a tocar el botón.",
        )
        return
    session.channel = channel
    session.intro_message = message
    session.task = asyncio.create_task(run_session(session))
    link_view = discord.ui.View()
    link_view.add_item(discord.ui.Button(style=discord.ButtonStyle.link, label="Ir al MD", url=message.jump_url))
    await reply(interaction, "Te mandé un MD para empezar la postulación.", view=link_view)


def drop_session(session):
    if sessions.get(session.user_id) is session:
        sessions.pop(session.user_id)


async def run_session(session):
    try:
        await play_session(session)
    except Exception:
        traceback.print_exc()
    finally:
        drop_session(session)


async def play_session(session):
    try:
        state, value = await asyncio.wait_for(session.waiter, timeout=max(session.start_deadline - time.time(), 1))
    except asyncio.TimeoutError:
        session.waiter = None
        await safe_edit(session.intro_message, build_intro_view(session, "vencida"))
        return
    session.waiter = None
    if state == "cancelada":
        await safe_edit(session.intro_message, build_intro_view(session, "cancelada"))
        return
    await safe_edit(session.intro_message, build_intro_view(session, "iniciada"))
    session.started_at = now()
    for index in range(len(session.questions)):
        state = await ask_question(session, index)
        if state is None:
            return
        if state == "cancelada":
            await send_dm_notice(
                session,
                "Cancelaste la postulación. No se envió nada; podés volver a empezar desde el panel cuando quieras.",
                CANCELLED_COLOR,
            )
            return
    await finish_session(session)


async def ask_question(session, index):
    question = session.questions[index]
    waiter = session.new_waiter(index)
    deadline = now() + question["time_limit"]
    try:
        message = await session.channel.send(view=build_question_view(session, index, deadline))
    except discord.HTTPException as error:
        print("No se pudo mandar una pregunta de postulación a " + str(session.user_id) + ": " + str(error))
        return None
    asked_at = time.time()
    try:
        state, answer = await asyncio.wait_for(waiter, timeout=max(deadline - time.time(), 1))
    except asyncio.TimeoutError:
        state = "sin_tiempo"
        answer = None
    session.waiter = None
    session.answers.append(
        {
            "question": question["text"],
            "kind": question["kind"],
            "time_limit": question["time_limit"],
            "state": state,
            "answer": answer,
            "seconds": int(time.time() - asked_at),
        }
    )
    await safe_edit(message, build_question_result_view(session, index, state, answer))
    return state


async def send_dm_notice(session, text, color):
    try:
        await session.channel.send(view=build_notice_view(text, color))
    except discord.HTTPException as error:
        print("No se pudo mandar un aviso de postulación a " + str(session.user_id) + ": " + str(error))


def build_application_data(session, submitted_at):
    return {
        "user": {
            "id": session.user_id,
            "name": session.user_name,
            "created_at": session.created_at,
            "joined_at": session.joined_at,
        },
        "started_at": session.started_at,
        "submitted_at": submitted_at,
        "answers": session.answers,
    }


async def finish_session(session):
    counts = count_states(session.answers)
    if counts["respondida"] == 0:
        await send_dm_notice(
            session,
            "No respondiste ninguna pregunta, así que la postulación no se envió. "
            "Podés volver a intentarlo desde el panel.",
            SKIPPED_COLOR,
        )
        return
    submitted_at = now()
    data = build_application_data(session, submitted_at)
    if session.test:
        await send_dm_notice(
            session,
            "## Prueba terminada\nAbajo tenés cómo le llegaría al staff. No se envió ni se guardó nada.",
            TEST_COLOR,
        )
        try:
            for view in build_review_views(0, data, "prueba"):
                await session.channel.send(view=view, allowed_mentions=discord.AllowedMentions.none())
        except discord.HTTPException as error:
            print("No se pudo mandar la vista previa de postulación: " + str(error))
        return
    application_id = database.create_staff_application(
        session.user_id,
        json.dumps(data, ensure_ascii=False),
        session.started_at,
        submitted_at,
    )
    delivered = await deliver_application(application_id)
    if delivered == False:
        database.clear_staff_application_cooldown(session.user_id)
        await send_dm_notice(
            session,
            "Terminaste la postulación pero no pude hacérsela llegar al staff. "
            "Avisale a un admin; mientras tanto podés volver a intentarlo desde el panel.",
            TIMEOUT_COLOR,
        )
        return
    note = SUBMITTED_SILENT_NOTE
    if config.STAFF_APPLY_NOTIFY_DENIED:
        note = SUBMITTED_NOTIFY_NOTE
    await send_dm_notice(session, SUBMITTED_TEXT + "\n" + note, ANSWERED_COLOR)


async def deliver_application(application_id):
    row = database.get_staff_application(application_id)
    channel = get_review_channel()
    if row is None or channel is None:
        print("No se encontró el canal de postulaciones (STAFF_APPLY_REVIEW_CHANNEL_ID).")
        return False
    data = json.loads(row["data"])
    last_message = None
    try:
        for view in build_review_views(application_id, data, "pendiente"):
            last_message = await channel.send(view=view, allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException as error:
        print("No se pudo enviar la postulación #" + str(application_id) + ": " + str(error))
        return False
    database.set_staff_application_message(application_id, channel.id, last_message.id)
    return True


async def notify_decision(user_id, accepted):
    if accepted == False and config.STAFF_APPLY_NOTIFY_DENIED == False:
        return "No se le avisa por MD."
    text = ACCEPTED_TEXT
    color = ACCEPTED_COLOR
    if accepted == False:
        text = DENIED_TEXT
        color = DENIED_COLOR
    text = text.replace("{guild}", get_main_guild_name())
    try:
        user = bot.get_user(user_id)
        if user is None:
            user = await bot.fetch_user(user_id)
        await user.send(view=build_notice_view(text, color))
    except discord.HTTPException:
        return "No se le pudo mandar MD (puede tener los MD cerrados)."
    return "Se le avisó por MD."


async def handle_start(interaction):
    user = interaction.user
    if user.id in sessions:
        await reply(interaction, "Ya tenés una postulación en curso. Revisá tus mensajes directos.")
        return
    left = get_cooldown_left(user.id)
    if left > 0:
        await reply(
            interaction,
            "⏳ Ya enviaste una postulación hace poco. Vas a poder enviar otra " + timestamp(now() + left, "R") + ".",
        )
        return
    if get_review_channel() is None:
        print("Postulaciones: falta configurar STAFF_APPLY_REVIEW_CHANNEL_ID o el bot no ve ese canal.")
        await reply(interaction, "Las postulaciones no están disponibles en este momento. Avisale al staff.")
        return
    questions = load_questions()
    if len(questions) == 0:
        await reply(interaction, "Las postulaciones no están disponibles en este momento.")
        return
    await open_session(interaction, questions, False)


async def get_session_for(interaction, token, index):
    session = sessions.get(interaction.user.id)
    if session is None or session.token != token:
        await reply(
            interaction,
            "Esta postulación ya no está activa. Si se cortó, podés volver a empezar desde el panel.",
        )
        return None
    if session.waiter is None or session.waiter.done() or session.index != index:
        await reply(interaction, "Esa pregunta ya pasó.")
        return None
    return session


def split_key(text):
    parts = text.split("_")
    if len(parts) < 2 or parts[1].lstrip("-").isdigit() == False:
        return None, None, None
    value = None
    if len(parts) > 2:
        value = parts[2]
    return parts[0], int(parts[1]), value


async def handle_begin(interaction, token):
    session = await get_session_for(interaction, token, -1)
    if session is None:
        return
    waiter = session.waiter
    await interaction.response.defer()
    resolve(waiter, "comenzar", None)


async def handle_cancel(interaction, token):
    session = sessions.get(interaction.user.id)
    if session is None or session.token != token:
        await reply(interaction, "Esta postulación ya no está activa.")
        return
    waiter = session.waiter
    if waiter is None or waiter.done():
        await reply(interaction, "Esperá un segundo y volvé a intentarlo.")
        return
    await interaction.response.defer()
    resolve(waiter, "cancelada", None)


async def handle_skip(interaction, key):
    token, index, value = split_key(key)
    if token is None:
        return
    session = await get_session_for(interaction, token, index)
    if session is None:
        return
    waiter = session.waiter
    await interaction.response.defer()
    resolve(waiter, "salteada", None)


async def handle_pick(interaction, key):
    token, index, value = split_key(key)
    if token is None:
        return
    session = await get_session_for(interaction, token, index)
    if session is None:
        return
    question = session.current_question()
    indexes = []
    for text in interaction.data.get("values", []):
        if text.isdigit() and int(text) < len(question["options"]):
            indexes.append(int(text))
    if len(indexes) == 0:
        await reply(interaction, "Elegí al menos una opción.")
        return
    indexes.sort()
    waiter = session.waiter
    await interaction.response.defer()
    resolve(waiter, "respondida", format_choices(question, indexes))


async def handle_choice(interaction, key):
    token, index, value = split_key(key)
    if token is None or value is None:
        return
    session = await get_session_for(interaction, token, index)
    if session is None:
        return
    question = session.current_question()
    mode = get_mode(question["kind"])
    answer = None
    if mode == "truefalse" and value in TRUE_FALSE:
        answer = TRUE_FALSE[value]
    if mode == "scale" and value.lstrip("-").isdigit() and int(value) in get_scale_values(question):
        answer = format_scale_answer(question, int(value))
    if answer is None:
        await reply(interaction, "Esa respuesta no es válida para esta pregunta.")
        return
    waiter = session.waiter
    await interaction.response.defer()
    resolve(waiter, "respondida", answer)


async def handle_review(interaction, text, accepted):
    if text.isdigit() == False:
        return
    application_id = int(text)
    if can_review(interaction.user) == False:
        await reply(interaction, "Solo admin+ o el Interview Team pueden revisar postulaciones.")
        return
    row = database.get_staff_application(application_id)
    if row is None:
        await reply(interaction, "No encontré esa postulación.")
        return
    status = "denegada"
    if accepted:
        status = "aceptada"
    decided_at = now()
    if database.decide_staff_application(application_id, status, interaction.user.id, decided_at) == False:
        await reply(interaction, "Esa postulación ya fue revisada.")
        return
    await interaction.response.defer()
    note = await notify_decision(row["user_id"], accepted)
    views = build_review_views(application_id, json.loads(row["data"]), status, interaction.user.id, decided_at, note)
    try:
        await interaction.edit_original_response(view=views[-1], allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException as error:
        print("No se pudo actualizar la postulación #" + str(application_id) + ": " + str(error))


async def handle_component(interaction, custom_id):
    if custom_id == START_ID:
        await handle_start(interaction)
        return
    if custom_id.startswith(ACCEPT_PREFIX):
        await handle_review(interaction, custom_id[len(ACCEPT_PREFIX):], True)
        return
    if custom_id.startswith(DENY_PREFIX):
        await handle_review(interaction, custom_id[len(DENY_PREFIX):], False)
        return
    if custom_id.startswith(BEGIN_PREFIX):
        await handle_begin(interaction, custom_id[len(BEGIN_PREFIX):])
        return
    if custom_id.startswith(CANCEL_PREFIX):
        await handle_cancel(interaction, custom_id[len(CANCEL_PREFIX):])
        return
    if custom_id.startswith(SKIP_PREFIX):
        await handle_skip(interaction, custom_id[len(SKIP_PREFIX):])
        return
    if custom_id.startswith(PICK_PREFIX):
        await handle_pick(interaction, custom_id[len(PICK_PREFIX):])
        return
    if custom_id.startswith(CHOICE_PREFIX):
        await handle_choice(interaction, custom_id[len(CHOICE_PREFIX):])


async def handle_message(message):
    if message.guild is not None or message.author.bot:
        return
    session = sessions.get(message.author.id)
    if session is None:
        return
    waiter = session.waiter
    question = session.current_question()
    if waiter is None or waiter.done() or question is None:
        return
    mode = get_mode(question["kind"])
    if mode == "text":
        answer = message.content.strip()
        for attachment in message.attachments:
            answer = answer + "\n" + attachment.url
        answer = answer.strip()
        if answer == "":
            return
        resolve(waiter, "respondida", shorten(answer, MAX_ANSWER_LENGTH))
        return
    if mode == "number":
        number = parse_number(message.content)
        if number is not None:
            resolve(waiter, "respondida", number)
            return
        await message.reply("Respondé solo con un número, por ejemplo `18`.", mention_author=False)
        return
    if session.hinted:
        return
    session.hinted = True
    await message.reply("Para esta pregunta usá los botones o el menú del mensaje de arriba.", mention_author=False)


class QuestionModal(discord.ui.Modal):
    def __init__(self, kind, question=None):
        title = "Nueva pregunta · " + KINDS[kind]["label"]
        if question is not None:
            title = "Editar pregunta · " + KINDS[kind]["label"]
        super().__init__(title=shorten(title, 45), timeout=900)
        self.kind = kind
        self.question_id = None
        default_text = None
        default_time = format_time(DEFAULT_TIME_LIMIT)
        old_mode = None
        if question is not None:
            self.question_id = question["id"]
            default_text = question["text"]
            default_time = format_time(question["time_limit"])
            old_mode = get_mode(question["kind"])
        self.text_input = discord.ui.TextInput(
            label="Pregunta",
            style=discord.TextStyle.paragraph,
            max_length=MAX_QUESTION_LENGTH,
            default=default_text,
        )
        self.add_item(self.text_input)
        self.options_input = None
        mode = KINDS[kind]["mode"]
        if mode == "select" or mode == "multiselect":
            default_options = None
            if old_mode == "select" or old_mode == "multiselect":
                default_options = "\n".join(question["options"])
            self.options_input = discord.ui.TextInput(
                label="Opciones (una por línea, de 2 a 25)",
                style=discord.TextStyle.paragraph,
                max_length=MAX_OPTIONS_TEXT,
                placeholder="Opción A\nOpción B\nOpción C",
                default=default_options,
            )
        if mode == "scale":
            default_range = "1-10"
            if old_mode == "scale":
                default_range = str(question["options"][0]) + "-" + str(question["options"][1])
            self.options_input = discord.ui.TextInput(
                label="Rango de la escala (mínimo-máximo)",
                max_length=9,
                placeholder="1-10",
                default=default_range,
            )
        if self.options_input is not None:
            self.add_item(self.options_input)
        self.time_input = discord.ui.TextInput(
            label="Tiempo para responder",
            max_length=20,
            placeholder="Ej: 90s, 5m, 1m30s (entre 15s y 60m)",
            default=default_time,
        )
        self.add_item(self.time_input)

    async def on_submit(self, interaction):
        text = self.text_input.value.strip()
        error = None
        options = []
        if text == "":
            error = "La pregunta no puede estar vacía."
        if error is None and self.options_input is not None:
            if KINDS[self.kind]["mode"] == "scale":
                options, error = parse_scale_range(self.options_input.value)
            else:
                options, error = parse_choice_options(self.options_input.value)
        time_limit = parse_time(self.time_input.value)
        if error is None and (time_limit < MIN_TIME_LIMIT or time_limit > MAX_TIME_LIMIT):
            error = "El tiempo tiene que estar entre 15s y 60m. Ejemplos: `90s`, `5m`, `1m30s`."
        if error is not None:
            await reply(
                interaction,
                error + "\n-# No se guardó nada. Tu pregunta, para que no la pierdas:\n"
                + quote_limited(text, 1500),
            )
            return
        options_text = json.dumps(options, ensure_ascii=False)
        if self.question_id is None:
            question_id = database.add_apply_question(self.kind, text, options_text, time_limit, now())
            position = get_question_position(question_id)
            await reply(
                interaction,
                "Pregunta agregada como la número " + str(position) + ".\n\n"
                + describe_question(question_from_row(database.get_apply_question(question_id)), position, 1000),
            )
            return
        if database.get_apply_question(self.question_id) is None:
            await reply(interaction, "Esa pregunta ya no existe; la habrán eliminado mientras la editabas.")
            return
        database.update_apply_question(self.question_id, self.kind, text, options_text, time_limit)
        position = get_question_position(self.question_id)
        await reply(
            interaction,
            "Pregunta " + str(position) + " actualizada.\n\n"
            + describe_question(question_from_row(database.get_apply_question(self.question_id)), position, 1000),
        )


class PanelTextModal(discord.ui.Modal, title="Texto del panel de postulaciones"):
    def __init__(self):
        super().__init__(timeout=900)
        self.text_input = discord.ui.TextInput(
            label="Texto (acepta el formato de Discord)",
            style=discord.TextStyle.paragraph,
            max_length=MAX_PANEL_LENGTH,
            default=get_panel_text(),
        )
        self.add_item(self.text_input)

    async def on_submit(self, interaction):
        text = self.text_input.value.strip()
        if text == "":
            await reply(interaction, "El texto no puede quedar vacío.")
            return
        database.set_staff_apply_setting(PANEL_TEXT_KEY, text)
        await interaction.response.defer(ephemeral=True)
        message = await fetch_panel_message()
        if message is None:
            await reply(interaction, "Texto guardado. Publicá el panel con `/postulacion panel`.")
            return
        try:
            await message.edit(view=build_panel_view())
        except discord.HTTPException as error:
            await reply(interaction, "Texto guardado, pero no pude actualizar el panel publicado: " + str(error))
            return
        await reply(interaction, "Texto guardado y panel actualizado: " + message.jump_url)


async def ensure_admin(interaction):
    if admin_check(interaction.user):
        return True
    await reply(interaction, "No estás autorizado para usar este comando.")
    return False


async def question_autocomplete(interaction, current):
    choices = []
    lowered = current.lower()
    for index, question in enumerate(load_questions()):
        name = str(index + 1) + ". [" + get_kind(question["kind"])["label"] + "] " + question["text"].replace("\n", " ")
        if lowered != "" and lowered not in name.lower():
            continue
        choices.append(discord.app_commands.Choice(name=shorten(name, 100), value=index + 1))
        if len(choices) == 25:
            break
    return choices


KIND_CHOICES = []
for kind_key, kind_info in KINDS.items():
    KIND_CHOICES.append(discord.app_commands.Choice(name=kind_info["label"], value=kind_key))


group = discord.app_commands.Group(
    name="postulacion",
    description="Postulaciones al staff: panel, preguntas y cooldowns.",
)


@group.command(name="panel", description="Publica el panel de postulaciones en este canal (o lo actualiza si ya está acá).")
async def panel_command(interaction):
    if await ensure_admin(interaction) == False:
        return
    await interaction.response.defer(ephemeral=True)
    existing = await fetch_panel_message()
    try:
        if existing is not None and existing.channel.id == interaction.channel.id:
            await existing.edit(view=build_panel_view())
            text = "Panel actualizado."
        else:
            message = await interaction.channel.send(view=build_panel_view())
            database.set_staff_apply_setting(PANEL_CHANNEL_KEY, str(message.channel.id))
            database.set_staff_apply_setting(PANEL_MESSAGE_KEY, str(message.id))
            text = "Panel publicado."
    except discord.HTTPException as error:
        await reply(interaction, "No pude publicar el panel: " + str(error))
        return
    warnings = []
    if config.STAFF_APPLY_REVIEW_CHANNEL_ID == 0:
        warnings.append("Falta `STAFF_APPLY_REVIEW_CHANNEL_ID` en el `.env`: hasta que lo cargues, el botón avisa que no hay postulaciones.")
    elif get_review_channel() is None:
        warnings.append("No veo el canal de `STAFF_APPLY_REVIEW_CHANNEL_ID`. Revisá el ID y que el bot tenga acceso.")
    if len(load_questions()) == 0:
        warnings.append("Todavía no hay preguntas. Agregalas con `/postulacion agregar`.")
    if len(warnings) > 0:
        text = text + "\n" + "\n".join(warnings)
    await reply(interaction, text)


@group.command(name="texto", description="Edita el texto del panel (requisitos, reglas y criterios).")
async def text_command(interaction):
    if await ensure_admin(interaction) == False:
        return
    await interaction.response.send_modal(PanelTextModal())


@group.command(name="agregar", description="Agrega una pregunta al final de la postulación.")
@discord.app_commands.describe(tipo="Tipo de pregunta")
@discord.app_commands.choices(tipo=KIND_CHOICES)
async def add_command(interaction, tipo: str):
    if await ensure_admin(interaction) == False:
        return
    await interaction.response.send_modal(QuestionModal(tipo))


@group.command(name="editar", description="Edita el texto, las opciones, el tiempo o el tipo de una pregunta.")
@discord.app_commands.describe(
    pregunta="Pregunta a editar",
    tipo="Nuevo tipo (dejalo vacío para mantener el actual)",
)
@discord.app_commands.choices(tipo=KIND_CHOICES)
@discord.app_commands.autocomplete(pregunta=question_autocomplete)
async def edit_command(interaction, pregunta: int, tipo: str = None):
    if await ensure_admin(interaction) == False:
        return
    question = get_question_by_position(pregunta)
    if question is None:
        await reply(interaction, "No hay ninguna pregunta número " + str(pregunta) + ". Mirá la lista con `/postulacion lista`.")
        return
    kind = tipo
    if kind is None:
        kind = question["kind"]
    if kind not in KINDS:
        kind = "desarrollo"
    await interaction.response.send_modal(QuestionModal(kind, question))


@group.command(name="eliminar", description="Elimina una pregunta de la postulación.")
@discord.app_commands.describe(pregunta="Pregunta a eliminar")
@discord.app_commands.autocomplete(pregunta=question_autocomplete)
async def delete_command(interaction, pregunta: int):
    if await ensure_admin(interaction) == False:
        return
    question = get_question_by_position(pregunta)
    if question is None:
        await reply(interaction, "No hay ninguna pregunta número " + str(pregunta) + ". Mirá la lista con `/postulacion lista`.")
        return
    database.delete_apply_question(question["id"])
    await reply(
        interaction,
        "Pregunta eliminada. Las que venían después subieron un lugar.\n\n" + describe_question(question, pregunta, 1000),
    )


@group.command(name="mover", description="Cambia el orden de una pregunta.")
@discord.app_commands.describe(
    pregunta="Pregunta a mover",
    posicion="Nueva posición (1 es la primera)",
)
@discord.app_commands.autocomplete(pregunta=question_autocomplete)
async def move_command(interaction, pregunta: int, posicion: int):
    if await ensure_admin(interaction) == False:
        return
    question_ids = []
    for row in database.get_apply_questions():
        question_ids.append(row["id"])
    if pregunta < 1 or pregunta > len(question_ids):
        await reply(interaction, "No hay ninguna pregunta número " + str(pregunta) + ". Mirá la lista con `/postulacion lista`.")
        return
    if posicion < 1:
        posicion = 1
    if posicion > len(question_ids):
        posicion = len(question_ids)
    moved = question_ids.pop(pregunta - 1)
    question_ids.insert(posicion - 1, moved)
    database.save_apply_question_order(question_ids)
    await reply(interaction, "La pregunta " + str(pregunta) + " ahora es la número " + str(posicion) + ".")


@group.command(name="lista", description="Muestra las preguntas de la postulación en orden.")
async def list_command(interaction):
    if await ensure_admin(interaction) == False:
        return
    questions = load_questions()
    if len(questions) == 0:
        await reply(interaction, "Todavía no hay preguntas. Agregalas con `/postulacion agregar`.")
        return
    total_time = 0
    for question in questions:
        total_time = total_time + question["time_limit"]
    entries = [
        "## Preguntas de la postulación (" + str(len(questions)) + ")\n"
        "-# Tiempo máximo total: " + format_time(total_time)
    ]
    for index, question in enumerate(questions):
        entries.append(describe_question(question, index + 1, 300))
    chunks = []
    current = ""
    for entry in entries:
        candidate = entry
        if current != "":
            candidate = current + "\n\n" + entry
        if len(candidate) > LIST_CHUNK_LENGTH and current != "":
            chunks.append(current)
            current = entry
        else:
            current = candidate
    chunks.append(current)
    for chunk in chunks:
        await reply(interaction, chunk)


@group.command(name="probar", description="Hacé la postulación vos por MD para probarla. No se envía ni cuenta como postulación.")
async def test_command(interaction):
    if await ensure_admin(interaction) == False:
        return
    if interaction.user.id in sessions:
        await reply(interaction, "Ya tenés una postulación en curso. Revisá tus mensajes directos.")
        return
    questions = load_questions()
    if len(questions) == 0:
        await reply(interaction, "Todavía no hay preguntas. Agregalas con `/postulacion agregar`.")
        return
    await open_session(interaction, questions, True)


@group.command(name="quitarcooldown", description="Deja que un usuario se vuelva a postular sin esperar el cooldown.")
@discord.app_commands.describe(usuario="Usuario al que se le quita el cooldown de postulación")
async def clear_cooldown_command(interaction, usuario: discord.User):
    if await ensure_admin(interaction) == False:
        return
    if get_cooldown_left(usuario.id) == 0:
        await reply(interaction, usuario.mention + " no tiene cooldown de postulación.")
        return
    database.clear_staff_application_cooldown(usuario.id)
    await reply(interaction, usuario.mention + " ya se puede volver a postular.")
