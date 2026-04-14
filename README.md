# Teletexto Deportivo Español

Aplicación de terminal estilo Teletexto clásico español para ver deportes en tiempo real usando la API pública de ESPN.

## Uso

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
python main.py

# O usar el ejecutable
./dist/TeletextoDeportivo.exe
```

## Controles

- `0-999` - Navegar a página
- `+` / `-` - Siguiente/anterior subpágina
- `b` - Atrás
- `h` - Página principal (100)
- `r` - Refrescar datos
- `q` - Salir

## Páginas

- **100** - Índice general
- **200** - Partidos en vivo (solo los que se están jugando ahora)
- **300** - Fútbol (LaLiga, Premier, Bundesliga, Serie A, Ligue 1, Champions, Europa)
- **400** - Deportes (NBA)
- **700** - Noticias

## Características v0.1

- Partidos en directo (solo los que se están jugando ahora)
- Estadísticas del partido al seleccionarlo (posesión, tiros, corners, etc.)
- Eventos del partido (goles, tarjetas)
- Clasificaciones completas de las principales ligas
- Partidos futuros
- Noticias deportivas

## Librerías usadas

- `rich` - Interfaz de terminal
- `httpx` - Cliente HTTP async
- `asyncio` - Programación async

---

# Documentación de la API ESPN (para futuras actualizaciones)

## Endpoints disponibles

### Scoreboard (partidos del día)
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard?dates={YYYYMMDD}
```

### Estadísticas del partido (incluidas en el scoreboard)
```
competition.competitors[].statistics[] - Array de estadísticas del equipo
```

**Estadísticas Soccer (fútbol):**
- `appearances` - Apariciones
- `foulsCommitted` - Faltas cometidas
- `wonCorners` - Corners ganados
- `goalAssists` - Asistencias
- `possessionPct` - Posesión %
- `shotAssists` - Asistencias de tiro
- `shotsOnTarget` - Tiros a puerta
- `totalGoals` - Goles
- `totalShots` - Tiros totales

**Estadísticas Basketball (baloncesto):**
- `rebounds` - Rebotes
- `avgRebounds` - Rebotes promedio
- `assists` - Asistencias
- `fieldGoalsAttempted` - Tiros intentados
- `fieldGoalsMade` - Tiros anotados
- `fieldGoalPct` - %TC
- `threePointFieldGoalsAttempted` - Tiros de 3 intentados
- `threePointFieldGoalsMade` - Tiros de 3 anotados
- `threePointFieldGoalPct` - %3P
- `freeThrowsAttempted` - Tiros libres intentados
- `freeThrowsMade` - Tiros libres anotados
- `freeThrowPct` - %TL
- `steals` - Robos
- `blocks` - Bloqueos
- `turnovers` - Pérdidas
- `fouls` - Faltas

### Detalles del partido
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard/{event_id}
```

**Datos del evento:**
- `id`, `uid` - Identificador
- `date` - Fecha/hora ISO
- `name` - Nombre del partido
- `shortName` - Nombre corto
- `season` - Temporada
- `status.type.description` - Estado (In Progress, Full Time, Scheduled, etc.)
- `status.type.detail` - Detalle (FT, Q1, etc.)
- `status.type.clock` - Tiempo del reloj
- `status.type.period` - Período/cuarto
- `venue` - Estadio
- `competitions[].format` - Formato del partido
- `competitions[].notes` - Notas
- `competitions[].attendance` - Asistencia
- `competitions[].broadcasts` - Emisoras de TV

**Datos del equipo (competitor):**
- `team.abbreviation` - Abreviatura
- `team.displayName` - Nombre completo
- `team.shortDisplayName` - Nombre corto
- `team.logo` - URL del logo
- `team.color` - Color hexadecimal
- `score` - Puntuación
- `winner` - Ganador (true/false/null)
- `homeAway` - Local/Visitante
- `records[]` - Registros (victorias/empates/derrotas)
- `leaders[]` - Líderes del equipo por categoría
- `statistics[]` - Estadísticas del equipo
- `linescores[]` - Puntuación por período/cuarto

### Leaderboards (líderes individuales)
```
competition.competitors[].leaders[]
```

**Estructura del líder:**
- `name` - Nombre de la estadística
- `displayName` - Nombre para mostrar
- `leaders[]` - Array de líderes
  - `athlete` - Datos del jugador
    - `id`, `name`, `displayName`, `headshot`
  - `value` - Valor numérico
  - `displayValue` - Valor formateado

### News (noticias)
```
GET https://now.core.api.espn.com/v1/sports/news?limit={n}
```

**Datos de noticia:**
- `id`, `nowId` - Identificador
- `type` - Tipo de noticia
- `headline` - Titular
- `description` - Descripción
- `published` - Fecha de publicación
- `source` - Fuente
- `images[]` - Imágenes
- `categories[]` - Categorías
- `keywords[]` - Palabras clave
- `links` - Enlaces relacionados

### Standing (clasificaciones)
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/standings
```

**Nota:** Este endpoint puede requerir parámetros de temporada.

### Teams (equipos)
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/teams
```

## Códigos de estado de partido

### Soccer
- `In Progress` - En juego
- `HT` - Descanso
- `Full Time` - Finalizado
- `Scheduled` - Programado
- `Delayed` - Retrasado

### Basketball
- `Q1`, `Q2`, `Q3`, `Q4` - Cuartos
- `In Progress` - En juego
- `HT` - Descanso
- `Final` - Finalizado
- `Scheduled` - Programado
- `Delayed` - Retrasado

## Posibles mejoras futuras

1. **Play-by-play** - Cronología del partido
2. **Estadísticas de jugadores** - Datos individuales de jugadores
3. **Cuotas y apuestas** - `competition.situation` (odds)
4. **Videos/highlights** - `competition.highlights`
5. **Más deportes** - NFL, MLB, NHL, tenis, etc.
6. **Clasificaciones por grupos** - Champions League, Eurocopa
7. **Calendario** - Partidos pasados y futuros
8. **Comparación de equipos** - Head-to-head
9. **Rachas** - Últimos resultados de equipos
10. **Lesiones** - Lesionados de cada equipo (disponible en `/injuries`)
11. **Draft** - Datos del draft (disponible en `/draft`)
12. **Rosters** - Plantillas de equipos
13. **Líneas de dinero** - Cuotas de apuestas
14. **TV regional** - Emisoras por región (`geoBroadcasts`)
15. **Notas de partido** - Información adicional (`notes`)

---

# API ESPN - DATOS COMPLETOS

## Endpoints funcionales encontrados

### Scoreboard (partidos)
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard?dates={YYYYMMDD}
```

### Detalles del partido
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard/{event_id}
```

### Equipos
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/teams
```

### Lesiones
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/injuries
```

### Draft
```
GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/draft
```

### Noticias
```
GET https://now.core.api.espn.com/v1/sports/news?limit={n}
```

## Deportes disponibles

### Fútbol Soccer
- `esp.1` - LaLiga
- `eng.1` - Premier League
- `ger.1` - Bundesliga
- `ita.1` - Serie A
- `fra.1` - Ligue 1
- `uefa.champions` - Champions League
- `uefa.europa` - Europa League
- `usa.1` - MLS
- `mex.1` - Liga MX
- `bra.1` - Brasileirão
- `arg.1` - Liga Argentina

### Baloncesto
- `nba` - NBA
- `wnba` - WNBA

### Fútbol Americano
- `nfl` - NFL

### Tenis
- `atp` - ATP
- `wta` - WTA

## Datos completos de un partido

### Event (raíz)
- `id`, `uid` - Identificador único
- `date` - Fecha/hora ISO 8601
- `name` - Nombre completo del partido
- `shortName` - Nombre corto
- `season` - Temporada
- `status.type.description` - Estado (In Progress, Full Time, etc.)
- `status.type.detail` - Detalle (FT, Q1, 2nd Half)
- `status.type.clock` - Reloj (9:57)
- `status.type.period` - Período actual
- `status.type.completed` - Booleano
- `status.type.state` - Estado (live, post, pre)
- `venue` - Estadio (id, name, capacity, location)
- `links[]` - URLs externas (live, boxscore, pbp)

### Competition (detalles del partido)
- `id`, `uid` - Identificador
- `date`, `startDate` - Fechas
- `attendance` - Asistencia
- `format` - Formato (periods, regulation time)
- `notes[]` - Notas adicionales
- `status.type` - Estado del partido
- `venue` - Datos del estadio
- `broadcasts[]` - Emisoras de TV
  - `market` - Tipo (national, local)
  - `names[]` - Nombres de cadenas
- `geoBroadcasts[]` - Emisoras por región
  - `type` - Tipo de broadcast
  - `market` - Mercado
  - `media` - Cadena
- `situation` - Situación de apuestas
- `playByPlayAvailable` - Si hay play-by-play
- `competitors[]` - Equipos

### Competitor (equipo)
- `id`, `uid` - Identificador
- `team` - Datos del equipo
  - `id`, `uid`
  - `name` - Nombre
  - `displayName` - Nombre para mostrar
  - `shortDisplayName` - Nombre corto
  - `abbreviation` - Abreviatura (3 letras)
  - `location` - Ciudad
  - `logo` - URL del logo
  - `color` - Color hexadecimal
  - `alternateColor` - Color alternativo
- `homeAway` - Local (home) o Visitante (away)
- `score` - Puntuación actual
- `winner` - Si ha ganado (true/false/null)
- `records[]` - Registros
  - `name` - Nombre del registro
  - `type` - Tipo (total, home, road)
  - `summary` - Resumen (W-L-D o record)
- `statistics[]` - Estadísticas del equipo
- `linescores[]` - Puntuación por período
  - `value` - Valor numérico
  - `displayValue` - Valor formateado
  - `period` - Período
- `leaders[]` - Líderes del equipo
- `type` - Tipo (team)

### Statistics (estadísticas de equipo)
**Fútbol:**
- `appearances` - Partidos jugados
- `foulsCommitted` - Faltas cometidas
- `wonCorners` - Corners ganados
- `goalAssists` - Asistencias
- `possessionPct` - Posesión %
- `shotAssists` - Asistencias de tiro
- `shotsOnTarget` - Tiros a puerta
- `totalGoals` - Goles
- `totalShots` - Tiros totales

**Baloncesto:**
- `points` - Puntos
- `rebounds` - Rebotes
- `assists` - Asistencias
- `fieldGoalsAttempted` - Tiros de campo intentados
- `fieldGoalsMade` - Tiros de campo anotados
- `fieldGoalPct` - % Tiros de campo
- `threePointFieldGoalsAttempted` - Tiros de 3 intentados
- `threePointFieldGoalsMade` - Tiros de 3 anotados
- `threePointFieldGoalPct` - % Tiros de 3
- `freeThrowsAttempted` - Tiros libres intentados
- `freeThrowsMade` - Tiros libres anotados
- `freeThrowPct` - % Tiros libres
- `steals` - Robos
- `blocks` - Bloqueos
- `turnovers` - Pérdidas de balón
- `fouls` - Faltas personales
- `plusMinus` - Plus/minus

### Linescores (desglose por cuarto/periodo)
- `value` - Puntuación numérica
- `displayValue` - Puntuación formateada
- `period` - Período/cuarto

### Leaders (líderes individuales)
- `name` - Nombre de la estadística
- `displayName` - Nombre para mostrar
- `shortDisplayName` - Nombre corto
- `leaders[]` - Array de líderes
  - `athlete` - Datos del jugador
    - `id` - ID del jugador
    - `uid`
    - `firstName`, `lastName`
    - `displayName` - Nombre completo
    - `headshot` - URL de foto
    - `position` - Posición
  - `value` - Valor numérico
  - `displayValue` - Valor formateado

### News (noticias)
- `id`, `nowId` - Identificador
- `type` - Tipo (story, headline)
- `headline` - Titular
- `description` - Descripción
- `published` - Fecha de publicación
- `source` - Fuente
- `images[]` - Imágenes
  - `url` - URL de imagen
  - `alt` - Texto alternativo
- `categories[]` - Categorías
- `keywords[]` - Palabras clave

### Injuries (lesiones)
- `athlete` - Datos del jugador
  - `id`, `displayName`, `position`
- `injury` - Datos de la lesión
  - `type` - Tipo de lesión
  - `status` - Estado (out, day-to-day, etc.)
  - `detail` - Detalle
- `team` - Equipo

## Códigos de estado

### Fútbol
| Estado | Descripción |
|--------|-------------|
| In Progress | En juego |
| HT | Descanso |
| Full Time | Finalizado |
| Scheduled | Programado |
| Delayed | Retrasado |
| Postponed | Aplazado |
| Canceled | Cancelado |

### Baloncesto
| Estado | Descripción |
|--------|-------------|
| Q1-Q4 | Cuartos |
| In Progress | En juego |
| HT | Descanso |
| Final | Finalizado |
| Scheduled | Programado |
| Delayed | Retrasado |

## Notas

- La API de ESPN es pública pero puede tener límites de rate
- Algunos endpoints pueden requerir parámetros adicionales (season, dates)
- Los datos son en tiempo real con delay mínimo
- La API puede cambiar sin previo aviso
- No todos los endpoints funcionan con todas las ligas
