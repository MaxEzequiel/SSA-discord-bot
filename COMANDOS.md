# Comandos

Todos son comandos de barra (`/`) y quedan registrados en el servidor normal y en el de staff. Ya no funcionan con `!`.

Los permisos (staff, admin+, puntos) siempre se validan contra tu usuario del **Discord normal**, así que podés usar los comandos desde el servidor de staff sin problema.

El rol **Developer** puede usar todos los comandos, botones y reacciones de aprobación como si fuera CEO. Alcanza con tenerlo en cualquiera de los dos servidores (`DEVELOPER` en el main, `STAFF_DEVELOPER` en el de staff). Además puede dar o quitar con `/rango` rangos que estén por encima de su propio rol. No aparece en los reportes de actividad ni en el staff de la semana o del mes.

## Copia de estructura y foros

- Ejecutar `python copiar_servidor.py` para iniciar el bot de sincronización.
- En el servidor destino, usar `/skideo_larper` con el permiso Administrar servidor.
- Primero copia roles, categorías y canales (texto/anuncios, voz, escenario y foro) por nombre: crea lo que falta y actualiza permisos y posiciones de lo que ya existe. Al terminar esa fase espera `COPY_PHASE_COOLDOWN_SECONDS` segundos (20 por defecto) y recién ahí copia las publicaciones de los foros, que tienen su propia pausa.
- El bot necesita estar en ambos servidores, tener Administrador en el emisor y Administrar roles/canales/hilos, acceso al historial y Adjuntar archivos en el destino; además el intent privilegiado Message Content debe estar habilitado en el portal de Discord. Si le falta un permiso o Discord rechaza un elemento, imprime el error y continúa con los demás.
- Antes de cada petición de escritura espera `COPY_STRUCTURE_DELAY_SECONDS` en roles y canales, y `COPY_DELAY_SECONDS` en foros (3 segundos cada uno por defecto). Si aparecen errores 429, subí esos valores.
- Al terminar, el comando muestra en el chat y en la consola la lista de todo lo que agregó como nuevo: roles, categorías, canales y temas de foro. Lo que ya existía solo se actualiza y no aparece en la lista.
- En los foros copia publicaciones activas y archivadas, sus respuestas, textos, embeds y archivos adjuntos. Las menciones a roles se reemplazan por las menciones a sus roles equivalentes en el destino. Cada imagen o video se sube en una petición separada como mensaje dentro del mismo tema; si Discord rechaza un archivo (por ejemplo, por tamaño), lo informa y continúa. Todos los mensajes aparecerán publicados por el bot, no por el autor original. Los emojis personalizados usados en etiquetas o como reacción predeterminada no se trasladan.
- Si el servidor destino no admite iconos o colores degradados de roles, los omite y avisa al finalizar; el resto de los roles se sincroniza normalmente.
- El rol configurado en `COPY_SKIP_ROLE_ID` se deja intacto; si existe su equivalente en el destino, se conserva su mapeo para los permisos de canales. Los demás roles que el bot no pueda modificar o reordenar se saltean y se informan al finalizar.
- Guarda la relación entre publicaciones y mensajes en `FORUM_COPY_STATE_DB` para actualizar las copias y no duplicarlas al ejecutar el comando de nuevo. Conservá ese archivo para mantener esa relación.
- No elimina canales, roles, publicaciones ni respuestas sobrantes del destino; tampoco copia miembros, reacciones ni roles administrados por integraciones.

## Paneles

- `/setupss` — admin, en el canal de guía. Publica el panel de SS.
- `/setupbypass` — admin, en el canal de bypass. Publica el panel de bypass.

##  Ticket ss

- **Reclamar / Cerrar ticket** — staff, desde el ticket.
- `/result` — staff. Abre el formulario del resultado; solo quien ejecutó el comando puede abrirlo desde los botones (también aplica a bypass). En tickets de SS las fotos son opcionales: si no hay, se registra sin pruebas y no se adjunta nada al resultado. En bypass las fotos siguen siendo obligatorias. La carga y publicación del resultado quedan registradas en el canal de logs.
- `/unclaim` — staff, quita el claim.
- `/remember` — staff, manda el recordatorio por MD con link al ticket.

## ticket Bypass

- `/bypassban usuario` — admin, banea de tickets de bypass.
- `/bypassunban usuario` — admin, quita el ban.
- `/bypasstop` — top 5 de bypassers. Si bypassed es "Sí" se suma 1 punto.
- El formulario de resultado bypass permite indicar si el usuario se publica como anónimo.

## Puntos (CO CEO / CEO / ADMIN)

- `/points tipo:bypass accion:add usuario:<usuario> cantidad:<puntos>`
- `/points tipo:bypass accion:remove usuario:<usuario> cantidad:<puntos>`
- `/points tipo:ss accion:add usuario:<usuario> cantidad:<puntos>`
- `/points tipo:ss accion:remove usuario:<usuario> cantidad:<puntos>`

El usuario se elige con el autocompletado del servidor. Cada uso deja un log naranja en el canal de logs.

## Cooldowns

- Cooldown por defecto: 7 días (`TEST_COOLDOWN`). Se aplica el rol con menor cooldown, en este orden: Booster 3 días (`BOOSTER_ROLE_ID` / `BOOSTER_COOLDOWN`), Staff del Mes 4 días (`STAFF_MONTH_ROLE_ID` / `STAFF_MONTH_COOLDOWN`, se busca en el servidor de staff) y VIP 5 días (`VIP_ROLE_ID` / `VIP_COOLDOWN`).
- `/cooldown [usuario]` — cualquier usuario puede ver su propio cooldown; con el parámetro opcional consulta a otro usuario (autocompletado).
- `/addcooldown usuario duracion` — admin, aplica un cooldown. La duración va en formato `7d`, `12h`, `30m` y reemplaza el cooldown que tuviera.
- `/removecooldown usuario` — admin, lo quita.

## Actividad

- `/actividad` — staff, reporte de puntos del staff.
- Los claimeos, unclaim, cargas de pruebas y resultados publicados se registran en el canal de logs.

## Moderación

- `/clear numero` — admin+ (validado contra el servidor normal), borra esa cantidad de mensajes del canal actual. Funciona en el Discord normal y en el de staff. Máximo 50.

## Strikes y warns del staff (admin+)

- `/warn usuario cantidad razon` — suma warns. Cada **5 warns** se convierte en **1 strike** y el sobrante queda guardado (ej: tenía 4 y le suman 3 → 1 strike y 2 warns).
- `/strike usuario razon` — suma 1 strike.
- `/strikeremove usuario cantidad` — resta strikes (nunca baja de 0).
- Al llegar a **3 strikes**: el bot lo expulsa (kick) del servidor de staff y le quita todos los roles de staff del servidor normal (STAFF, ADMIN, HEAD_ADMIN, CO_CEO, CEO).
- Cada strike se avisa en `STRIKE_CHANNEL_ID` con el formato `<@usuario> 1/3 — razón`.
- `/bypassactivity add usuario` — lo excluye de los strikes por inactividad (no se le da strike ni se avisa).
- `/bypassactivity remove usuario` — lo vuelve a incluir.
- `/bypassactivity list` — lista de staff exentos.

## Cierres automáticos

- **Domingo** a la hora de `ACTIVIDAD_HORA`: se manda el embed final de actividad semanal a `WEEKLY_ACTIVITY_CHANNEL_ID` y después se revisan los staff con el rol `STAFF` del servidor normal: si tienen menos de **5 puntos** en la semana se les suma 1 strike (los exentos de `/bypassactivity` no reciben strike ni aviso).
- **Último día del mes** a la hora de `ACTIVIDAD_HORA`: se manda el embed final de actividad mensual a `MONTHLY_ACTIVITY_CHANNEL_ID`.

## Rangos (head staff en adelante)

Reemplaza al viejo `/addrole`. Se valida contra tu usuario del Discord normal (HEAD_ADMIN, CO_CEO o CEO).

- `/rango dar usuario rol [duracion]` — da un rango. Sin duración (o con `permanente`) queda para siempre. Con duración (`30m`, `12h`, `7d`, `1w 2d`, `1h30m`) se quita solo al vencer, aunque el bot se reinicie en el medio.
  - Si ya lo tenía temporal: con otra duración se reemplaza el vencimiento; sin duración pasa a permanente.
  - Si lo tenía permanente y le pasás una duración, pasa a ser temporal.
- `/rango quitar usuario rol` — saca el rango (y cancela el vencimiento si era temporal).
- `/rango ver usuario` — muestra los rangos temporales con su vencimiento y los permanentes.
- No deja tocar @everyone, roles de integraciones (bots, booster), roles por encima del bot, ni roles iguales o superiores a tu rol más alto (salvo el dueño del servidor).
- Cada cambio queda en el canal de logs.

## Giveaways (admin en adelante)

- `/giveaway crear premio duracion ganadores [descripcion] [imagen] [canal] [mencionar]` — publica el giveaway. Duración de `1m` a `60d`, de 1 a 20 ganadores. `mencionar` (activado por defecto) pinguea el rol de pings **Giveaways** de los autoroles, si está configurado.
- Para participar se toca **🎉 Participar**. Si ya estás adentro, el bot te ofrece un botón para salir. El contador de participantes se actualiza cada pocos segundos.
- Al terminar, el bot edita el giveaway, elige ganadores al azar entre los participantes que siguen en el servidor y los menciona en el canal.
- **El premio no se entrega solo.** El anuncio de ganadores muestra el texto de `GIVEAWAY_CLAIM_MESSAGE` (por defecto, que abran un ticket para reclamarlo).
- `/giveaway terminar giveaway` — lo termina ya y elige ganadores.
- `/giveaway reroll giveaway [ganadores]` — elige ganadores nuevos de un giveaway terminado, sin repetir a los que ya ganaron.
- `/giveaway cancelar giveaway` — lo cancela sin ganadores.
- `/giveaway lista` — giveaways activos.
- El parámetro `giveaway` se elige con el autocompletado.
- Los giveaways sobreviven a los reinicios: si el bot estaba apagado cuando uno vencía, lo termina apenas vuelve.
- Creación, cierre, reroll y cancelación quedan en el canal de logs.

## Autoroles

- `/setupautoroles [panel]` — admin+, publica en el canal actual el panel de idioma, el de pings o los dos.
- **Idioma** (Español, English): un solo idioma a la vez. Elegir otro reemplaza al anterior y tocar el tuyo lo quita. Las respuestas del bot salen en el idioma elegido.
- **Pings** (Promo, Giveaways, Partnerships, Randoms, Actualizaciones): cada botón activa o quita ese ping y el bot te muestra cuáles tenés.
- Los roles se cargan en el `.env` (`AUTOROLE_LANG_*` y `AUTOROLE_PING_*`). Mientras estén vacíos el botón avisa que el rol no está configurado. Se pueden publicar los paneles antes: al cargar los roles y reiniciar el bot, los botones ya funcionan sin volver a publicar.
- El bot necesita **Gestionar roles** y que su rol esté por encima de estos roles.
- Para sumar un idioma: agregar una entrada en `AUTOROLE_LANGUAGES` (`config.py`) con su variable en el `.env`, opcionalmente sus textos en `TEXTS` (`autoroles.py`), y volver a publicar el panel de idioma.

## Postulaciones al staff

- `/postulacion panel` — admin+. Publica en el canal actual (el de Staff Apply del Discord main) el panel con los requisitos, reglas y criterios y el botón **📝 Postularme**. Si ya hay un panel en ese canal lo actualiza en vez de duplicarlo.
- `/postulacion texto` — admin+. Edita el texto del panel (acepta formato de Discord, hasta 3500 caracteres) y actualiza el panel publicado. Por defecto trae los requisitos, reglas y criterios actuales.
- Al tocar **Postularme** el bot le manda un MD al usuario con las instrucciones y un botón **Comenzar** (tiene 10 minutos para arrancar). Después le manda las preguntas de a una:
  - Cada pregunta tiene su tiempo límite, que se ve como cuenta regresiva. Si se termina, queda sin responder y pasa a la siguiente.
  - **Saltear** la deja en blanco. **Cancelar postulación** corta todo sin enviar nada.
  - Si no respondió ninguna pregunta (todas salteadas o vencidas), no se envía nada y no corre el cooldown.
  - Si tiene los MD cerrados, el botón le avisa que los active.
- Las respuestas llegan a `STAFF_APPLY_REVIEW_CHANNEL_ID` (servidor de staff) con los datos de la cuenta, cuánto tardó en cada respuesta y los botones **Aceptar** y **Denegar**. Si la postulación es larga se parte en varios mensajes y los botones quedan en el último. Los `@everyone` o menciones que escriba el usuario no pinguean.
- Pueden aceptar o denegar los admin+ y quienes tengan el rol `INTERVIEW_TEAM_ROLE_ID`. Al aceptar, al usuario le llega por MD que espere a que un miembro del Interview Team se comunique con él. Al denegar no se le avisa (según las reglas, sin respuesta en 3 días está rechazada), salvo que `STAFF_APPLY_NOTIFY_DENIED=true`. El mensaje queda marcado con quién decidió y cuándo.
- Cooldown entre postulaciones: `STAFF_APPLY_COOLDOWN` (7d por defecto, por la regla de un formulario por semana).
- `/postulacion quitarcooldown usuario` — admin+, deja que se vuelva a postular sin esperar.
- Si el bot se reinicia mientras alguien está respondiendo, esa postulación se pierde (no se envía ni corre el cooldown) y tiene que volver a empezar desde el panel. Los botones de Aceptar/Denegar sí siguen funcionando después de un reinicio.

### Preguntas (admin+)

Las preguntas no vienen cargadas: se arman desde Discord.

- `/postulacion agregar tipo` — abre un formulario con la pregunta, las opciones (si el tipo las usa) y el tiempo para responder (`90s`, `5m`, `1m30s`; entre 15s y 60m, 5m por defecto). Se agrega al final.
- `/postulacion editar pregunta [tipo]` — cambia el texto, las opciones, el tiempo o el tipo.
- `/postulacion eliminar pregunta`
- `/postulacion mover pregunta posicion`
- `/postulacion lista` — todas las preguntas en orden, con tipo, tiempo y opciones.
- `/postulacion probar` — hacés la postulación vos por MD y al final te llega cómo la vería el staff. No se envía, no se guarda y no aplica cooldown.
- El parámetro `pregunta` se elige con el autocompletado (o escribiendo su número de orden).
- Si se edita una pregunta mientras alguien está respondiendo, esa persona sigue con la versión que tenía al empezar.

| Tipo | Cómo responde el usuario |
| --- | --- |
| Desarrollo | Un mensaje de texto. Si adjunta archivos se guarda el link. |
| Número | Un mensaje con un número. Si escribe otra cosa el bot le pide un número. |
| Opción única | Menú con las opciones (de 2 a 25, una por línea al crearla, hasta 100 caracteres cada una). |
| Selección múltiple | Igual, pero puede marcar varias. |
| Verdadero o falso | Dos botones. |
| Escala | Botones con números. El rango se define al crearla (`1-10`, `1-5`, `0-10`; hasta 11 valores). |
