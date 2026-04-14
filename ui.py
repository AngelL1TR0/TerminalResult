"""
ui.py - Interfaz simple del Teletexto Deportivo
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text


console = Console(force_terminal=True, width=80, height=25)


class Renderer:
    def __init__(self):
        self.console = console

    def print_banner(self):
        self.console.clear()
        self.console.print("\n[bold yellow]TELETEXTO DEPORTIVO[/bold yellow]\n")

    def print_loading(self, msg):
        self.console.print(f"[yellow]>> {msg}[/yellow]")

    def print_error(self, msg):
        self.console.print(f"[red]XX {msg}[/red]")

    def render(self, content, page: str, subpage: int = 1, total: int = 1):
        self.console.clear()
        self.console.print(f"[bold white on red] P{page} ", end="")
        if total > 1:
            self.console.print(f"[{subpage}/{total}]", end="")
        self.console.print(" " * 50)
        self.console.print(content)
        self.console.print("\n[cyan]h:Inicio  b:Atras  r:Actualizar  +/-:Mas  0-9:Seleccionar[/cyan]")


class Pages:
    @staticmethod
    def page_100(renderer: Renderer, app, api):
        content = Text()
        content.append("=" * 50 + "\n", style="bold yellow")
        content.append("     TELETEXTO DEPORTIVO\n", style="bold yellow")
        content.append("=" * 50 + "\n\n", style="bold yellow")
        
        content.append("  [200] Directo\n", style="white")
        content.append("  [300] Futbol\n", style="white")
        content.append("  [400] Deportes\n", style="white")
        content.append("  [700] Noticias\n", style="white")
        
        content.append("\n[dim]Selecciona una opcion[/dim]", style="dim")
        
        panel = Panel(content, padding=(1, 2))
        renderer.render(panel, "100")

    @staticmethod
    def page_200(renderer: Renderer, app, api):
        events = app.live_events
        details = app.match_details
        
        title = "[bold red]DIRECTO (escribe numero)[/bold red]"
        content = Text()
        
        if details:
            sport = details.get("sport", "soccer")
            content = Text()
            content.append(f"  {details['home']} {details['home_score']}-{details['away_score']} {details['away']}\n", style="bold white")
            content.append(f"Status: {details.get('detail', '')}\n\n", style="dim cyan")
            
            if sport == "soccer":
                home_stats = details.get('home_stats', [])
                away_stats = details.get('away_stats', [])
                
                if home_stats and away_stats:
                    content.append("ESTADISTICAS:\n", style="bold yellow")
                    content.append("-" * 40 + "\n", style="dim")
                    content.append(f"{'Stat':<14} {details['home']:<6} {details['away']}\n", style="bold cyan")
                    
                    stat_names = {
                        'possessionPct': 'Posesion', 'totalShots': 'Tiros',
                        'shotsOnTarget': 'Marco', 'wonCorners': 'Corners',
                        'foulsCommitted': 'Faltas', 'shotAssists': 'Asist.',
                    }
                    
                    for stat in home_stats:
                        name = stat.get('name', '')
                        display = stat_names.get(name, name)
                        home_val = stat.get('displayValue', '-')
                        
                        away_val = '-'
                        for a_stat in away_stats:
                            if a_stat.get('name') == name:
                                away_val = a_stat.get('displayValue', '-')
                                break
                        
                        content.append(f"{display:<14} {home_val:<6} {away_val}\n", style="white")
            
            events_list = details.get('events', [])
            if events_list:
                content.append("\nEVENTOS:\n", style="bold yellow")
                content.append("-" * 40 + "\n", style="dim")
                
                for e in events_list[:12]:
                    if e.get('is_goal'):
                        content.append(f"  [{e['clock']}] GOL {e['team']} - {e['player']}\n", style="bold green")
                    elif e.get('is_red'):
                        content.append(f"  [{e['clock']}] ROJ {e['team']}\n", style="bold red")
                    elif e.get('is_yellow'):
                        content.append(f"  [{e['clock']}] AMAR {e['team']}\n", style="bold yellow")
            
            panel = Panel(content, title="[bold green]PARTIDO[/bold green]", padding=(1, 2))
            renderer.render(panel, "200")
            return
        
        if not events:
            content = Text("\n[yellow]No hay partidos en directo.[/yellow]\n")
            panel = Panel(content, padding=(1, 2))
            renderer.render(panel, "200")
            return
        
        per_page = 10
        total_pages = max(1, (len(events) + per_page - 1) // per_page)
        subpage = min(app.subpage, total_pages)
        start = (subpage - 1) * per_page
        end = start + per_page
        page_events = events[start:end]
        
        table = Table(show_header=True, header_style="bold white on red")
        table.add_column("#", style="yellow", width=3)
        table.add_column("Partido", style="white")
        table.add_column("Res", style="yellow")
        table.add_column("Estado", style="cyan")
        
        idx = start + 1
        for ev in page_events:
            score = f"{ev['home_score']}-{ev['away_score']}"
            status_style = "green" if ev.get('detail', '').upper() == 'FT' else "cyan"
            table.add_row(
                str(idx),
                f"{ev['home']} vs {ev['away']}",
                f"[bold]{score}[/bold]",
                f"[{status_style}]{ev['detail'][:18]}[/{status_style}]"
            )
            idx += 1
        
        panel = Panel(table, title=title, padding=(0, 1))
        renderer.render(panel, "200", subpage, total_pages)

    @staticmethod
    def page_300(renderer: Renderer, app, api):
        content = Text()
        content.append("=" * 50 + "\n", style="bold yellow")
        content.append("        FUTBOL\n", style="bold yellow")
        content.append("=" * 50 + "\n\n", style="bold yellow")
        
        content.append("  [301] LaLiga\n", style="white")
        content.append("  [302] Premier League\n", style="white")
        content.append("  [303] Bundesliga\n", style="white")
        content.append("  [304] Serie A\n", style="white")
        content.append("  [305] Ligue 1\n", style="white")
        content.append("  [306] Champions League\n", style="white")
        content.append("  [307] Europa League\n", style="white")
        
        panel = Panel(content, padding=(1, 2))
        renderer.render(panel, "300")

    @staticmethod
    def page_400(renderer: Renderer, app, api):
        content = Text()
        content.append("=" * 50 + "\n", style="bold yellow")
        content.append("      DEPORTES\n", style="bold yellow")
        content.append("=" * 50 + "\n\n", style="bold yellow")
        
        content.append("  [401] NBA\n", style="white")
        
        panel = Panel(content, padding=(1, 2))
        renderer.render(panel, "400")

    @staticmethod
    def _league_page(renderer: Renderer, app, api, league_name: str, page_num: str):
        events = [e for e in app.live_events if e.get("league") == league_name]
        future = [e for e in app.future_events if e.get("league") == league_name]
        standings = app.standings.get(league_name, [])
        details = app.match_details
        
        title = f"[bold red]{league_name.upper()}[/bold red]"
        
        if details:
            sport = details.get("sport", "soccer")
            content = Text()
            content.append(f"  {details['home']} {details['home_score']}-{details['away_score']} {details['away']}\n", style="bold white")
            content.append(f"Status: {details.get('detail', '')}\n\n", style="dim cyan")
            
            if sport == "soccer":
                home_stats = details.get('home_stats', [])
                away_stats = details.get('away_stats', [])
                
                if home_stats and away_stats:
                    content.append("ESTADISTICAS:\n", style="bold yellow")
                    content.append("-" * 40 + "\n", style="dim")
                    content.append(f"{'Stat':<14} {details['home']:<6} {details['away']}\n", style="bold cyan")
                    
                    stat_names = {
                        'possessionPct': 'Posesion', 'totalShots': 'Tiros',
                        'shotsOnTarget': 'Marco', 'wonCorners': 'Corners',
                        'foulsCommitted': 'Faltas', 'shotAssists': 'Asist.',
                    }
                    
                    for stat in home_stats:
                        name = stat.get('name', '')
                        display = stat_names.get(name, name)
                        home_val = stat.get('displayValue', '-')
                        
                        away_val = '-'
                        for a_stat in away_stats:
                            if a_stat.get('name') == name:
                                away_val = a_stat.get('displayValue', '-')
                                break
                        
                        content.append(f"{display:<14} {home_val:<6} {away_val}\n", style="white")
            
            events_list = details.get('events', [])
            if events_list:
                content.append("\nEVENTOS:\n", style="bold yellow")
                content.append("-" * 40 + "\n", style="dim")
                
                for e in events_list[:12]:
                    if e.get('is_goal'):
                        content.append(f"  [{e['clock']}] GOL {e['team']} - {e['player']}\n", style="bold green")
                    elif e.get('is_red'):
                        content.append(f"  [{e['clock']}] ROJ {e['team']}\n", style="bold red")
                    elif e.get('is_yellow'):
                        content.append(f"  [{e['clock']}] AMAR {e['team']}\n", style="bold yellow")
            
            panel = Panel(content, title="[bold green]PARTIDO[/bold green]", padding=(1, 2))
            renderer.render(panel, page_num)
            return
        
        content = Text()
        content.append("=" * 50 + "\n", style="bold yellow")
        content.append(f"     {league_name.upper()}\n", style="bold yellow")
        content.append("=" * 50 + "\n\n", style="bold yellow")
        
        content.append("PARTIDOS EN VIVO:\n", style="bold cyan")
        if not events:
            content.append("  No hay partidos en directo\n", style="dim")
        else:
            for i, ev in enumerate(events[:8], 1):
                score = f"{ev['home_score']}-{ev['away_score']}"
                content.append(f"  {i}. {ev['home']} {score} {ev['away']} [{ev['detail']}]\n", style="white")
        
        if future:
            content.append("\nPARTIDOS FUTUROS:\n", style="bold cyan")
            for i, ev in enumerate(future[:5], 1):
                content.append(f"  {i+10}. {ev['home']} vs {ev['away']} [{ev.get('date', '')}]\n", style="dim")
        
        content.append("\nCLASIFICACION:\n", style="bold cyan")
        if not standings:
            content.append("  Cargando...\n", style="dim")
        else:
            for i, t in enumerate(standings[:20], 1):
                pts = t.get('points', '0')
                content.append(f"  {i:2}. {t['abbrev']:<4} {pts:>3} pts\n", style="white")
        
        content.append("\n[dim]Escribe numero para ver partido[/dim]", style="dim")
        
        panel = Panel(content, title=title, padding=(1, 2))
        renderer.render(panel, page_num)

    @staticmethod
    def page_301(r, a, api): Pages._league_page(r, a, api, "LaLiga", "301")
    @staticmethod
    def page_302(r, a, api): Pages._league_page(r, a, api, "Premier League", "302")
    @staticmethod
    def page_303(r, a, api): Pages._league_page(r, a, api, "Bundesliga", "303")
    @staticmethod
    def page_304(r, a, api): Pages._league_page(r, a, api, "Serie A", "304")
    @staticmethod
    def page_305(r, a, api): Pages._league_page(r, a, api, "Ligue 1", "305")
    @staticmethod
    def page_306(r, a, api): Pages._league_page(r, a, api, "Champions League", "306")
    @staticmethod
    def page_307(r, a, api): Pages._league_page(r, a, api, "Europa League", "307")
    @staticmethod
    def page_401(r, a, api): Pages._league_page(r, a, api, "NBA", "401")

    @staticmethod
    def page_700(renderer: Renderer, app, api):
        content = Text()
        content.append("=" * 50 + "\n", style="bold yellow")
        content.append("      NOTICIAS\n", style="bold yellow")
        content.append("=" * 50 + "\n\n", style="bold yellow")
        
        news = app.news
        if not news:
            content.append("[yellow]Cargando...[/yellow]\n", style="white")
        else:
            for i, n in enumerate(news[:12], 1):
                headline = n.get('headline', '')[:45]
                content.append(f"  {i}. {headline}...\n", style="white")
        
        panel = Panel(content, padding=(1, 2))
        renderer.render(panel, "700")

    @staticmethod
    def page_not_found(renderer: Renderer, app, page: str):
        content = Text()
        content.append(f"\n[yellow]Pagina {page} no encontrada.[/yellow]\n\n", style="white")
        content.append("  [100] Volver al inicio\n", style="white")
        panel = Panel(content, padding=(1, 2))
        renderer.render(panel, page)

    @staticmethod
    def get(page: str):
        pages = {
            "100": Pages.page_100,
            "200": Pages.page_200,
            "300": Pages.page_300,
            "301": Pages.page_301,
            "302": Pages.page_302,
            "303": Pages.page_303,
            "304": Pages.page_304,
            "305": Pages.page_305,
            "306": Pages.page_306,
            "307": Pages.page_307,
            "400": Pages.page_400,
            "401": Pages.page_401,
            "700": Pages.page_700,
        }
        return pages.get(page)
