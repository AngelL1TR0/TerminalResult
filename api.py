"""
api.py - API ESPN simplificada
"""

import asyncio
import httpx
from datetime import datetime, timedelta

API_TIMEOUT = 10


class SportsAPI:
    def __init__(self):
        self.site_client = httpx.AsyncClient(timeout=API_TIMEOUT, limits=httpx.Limits(max_connections=10, max_keepalive_connections=5))
        self.core_client = httpx.AsyncClient(timeout=API_TIMEOUT, limits=httpx.Limits(max_connections=10, max_keepalive_connections=5))
        self.now_client = httpx.AsyncClient(timeout=API_TIMEOUT, limits=httpx.Limits(max_connections=5, max_keepalive_connections=2))
        
        self.base_url = "https://site.api.espn.com/apis/site/v2"
        self.base_url_v2 = "https://site.api.espn.com/apis/v2"
        self.core_url = "https://sports.core.api.espn.com/v2"
        self.now_url = "https://now.core.api.espn.com/v1"
        
        # ONLY THE REQUESTED LEAGUES
        self.leagues = [
            ("soccer", "esp.1", "LaLiga"),
            ("soccer", "eng.1", "Premier League"),
            ("soccer", "ger.1", "Bundesliga"),
            ("soccer", "ita.1", "Serie A"),
            ("soccer", "fra.1", "Ligue 1"),
            ("soccer", "uefa.champions", "Champions League"),
            ("soccer", "uefa.europa", "Europa League"),
            ("basketball", "nba", "NBA"),
        ]
        
        self.standings_map = {
            "LaLiga": ("soccer", "esp.1"),
            "Premier League": ("soccer", "eng.1"),
            "Bundesliga": ("soccer", "ger.1"),
            "Serie A": ("soccer", "ita.1"),
            "Ligue 1": ("soccer", "fra.1"),
            "Champions League": ("soccer", "uefa.champions"),
            "Europa League": ("soccer", "uefa.europa"),
            "NBA": ("basketball", "nba"),
        }

    async def get_future_events(self, days_ahead: int = 7):
        """Obtiene eventos futuros."""
        from datetime import datetime, timedelta
        events = []
        
        start_date = datetime.now()
        dates = [(start_date + timedelta(days=i)).strftime("%Y%m%d") for i in range(1, days_ahead + 1)]
        
        for sport, league_slug, league_name in self.leagues:
            for date in dates[:3]:
                url = f"{self.base_url}/sports/{sport}/{league_slug}/scoreboard"
                try:
                    resp = await self.site_client.get(url, params={"dates": date})
                    if resp.status_code != 200:
                        continue
                    data = resp.json()
                    
                    for event in data.get("events", []):
                        comp = event.get("competitions", [{}])[0]
                        if comp:
                            competitors = comp.get("competitors", [])
                            if len(competitors) >= 2:
                                events.append({
                                    "id": event.get("id", ""),
                                    "home": competitors[0].get("team", {}).get("abbreviation", "?"),
                                    "away": competitors[1].get("team", {}).get("abbreviation", "?"),
                                    "home_name": competitors[0].get("team", {}).get("displayName", ""),
                                    "away_name": competitors[1].get("team", {}).get("displayName", ""),
                                    "home_score": competitors[0].get("score", "-"),
                                    "away_score": competitors[1].get("score", "-"),
                                    "status": event.get("status", {}).get("type", {}).get("description", ""),
                                    "detail": event.get("status", {}).get("type", {}).get("detail", ""),
                                    "league": league_name,
                                    "league_slug": league_slug,
                                    "sport": sport,
                                    "date": date,
                                })
                except Exception:
                    pass
        return events

    async def get_live_events(self):
        """Obtiene todos los eventos (hoy)."""
        events = []
        
        live_statuses = ["In Progress", "Q1", "Q2", "Q3", "Q4", "HT", "Delayed"]
        
        for sport, league_slug, league_name in self.leagues:
            url = f"{self.base_url}/sports/{sport}/{league_slug}/scoreboard"
            try:
                resp = await self.site_client.get(url)
                if resp.status_code != 200:
                    continue
                data = resp.json()
                
                for event in data.get("events", []):
                    status = event.get("status", {}).get("type", {}).get("description", "")
                    if status not in live_statuses:
                        continue
                    
                    comp = event.get("competitions", [{}])[0]
                    if comp:
                        competitors = comp.get("competitors", [])
                        if len(competitors) >= 2:
                            events.append({
                                "id": event.get("id", ""),
                                "home": competitors[0].get("team", {}).get("abbreviation", "?"),
                                "away": competitors[1].get("team", {}).get("abbreviation", "?"),
                                "home_name": competitors[0].get("team", {}).get("displayName", ""),
                                "away_name": competitors[1].get("team", {}).get("displayName", ""),
                                "home_score": competitors[0].get("score", "-"),
                                "away_score": competitors[1].get("score", "-"),
                                "status": event.get("status", {}).get("type", {}).get("description", ""),
                                "detail": event.get("status", {}).get("type", {}).get("detail", ""),
                                "league": league_name,
                                "league_slug": league_slug,
                                "sport": sport,
                            })
            except Exception:
                pass
        return events

    async def get_standings(self, league_name: str):
        """Obtiene clasificaciones."""
        if league_name not in self.standings_map:
            return []
        
        sport, league_slug = self.standings_map[league_name]
        url = f"{self.base_url_v2}/sports/{sport}/{league_slug}/standings"
        
        try:
            resp = await self.site_client.get(url)
            if resp.status_code != 200:
                return []
            
            data = resp.json()
            standings = []
            
            for child in data.get("children", []):
                entries = child.get("standings", {}).get("entries", [])
                if isinstance(entries, dict):
                    entries = list(entries.values())
                
                for entry in entries:
                    team = entry.get("team", {})
                    stats = entry.get("stats", [])
                    if isinstance(stats, dict):
                        stats = list(stats.values())
                    
                    games = next((s.get("value", "0") for s in stats if s.get("name") == "gamesPlayed"), "-")
                    wins = next((s.get("value", "0") for s in stats if s.get("name") == "wins"), "-")
                    losses = next((s.get("value", "0") for s in stats if s.get("name") == "losses"), "-")
                    draws = next((s.get("value", "0") for s in stats if s.get("name") == "ties"), "-")
                    points = next((s.get("value", "0") for s in stats if s.get("name") == "points"), "-")
                    
                    for v in [games, wins, losses, draws, points]:
                        try:
                            if v != "-":
                                v = str(int(float(v)))
                        except:
                            pass
                    
                    standings.append({
                        "name": team.get("displayName", team.get("abbreviation", "?")),
                        "abbrev": team.get("abbreviation", "?"),
                        "wins": wins,
                        "losses": losses,
                        "draws": draws,
                        "points": points,
                        "games": games,
                    })
            
            return standings[:20]
        except:
            return []

    async def get_news(self, limit: int = 10):
        """Obtiene noticias."""
        try:
            resp = await self.now_client.get(f"{self.now_url}/sports/news", params={"limit": limit})
            if resp.status_code != 200:
                return []
            
            data = resp.json()
            news = []
            for h in data.get("headlines", [])[:limit]:
                news.append({
                    "headline": h.get("headline", ""),
                    "time": h.get("published", "")[:16].replace("T", " "),
                    "source": h.get("source", "ESPN"),
                })
            return news
        except:
            return []

    async def get_match_details(self, event_id: str, league_slug: str, sport: str = "soccer"):
        """Obtiene detalles COMPLETOS del partido."""
        url = f"{self.base_url}/sports/{sport}/{league_slug}/scoreboard"
        
        try:
            resp = await self.site_client.get(url)
            if resp.status_code != 200:
                return None
            
            data = resp.json()
            
            for event in data.get("events", []):
                if event.get("id") != event_id:
                    continue
                
                comp = event.get("competitions", [{}])[0]
                if not comp:
                    return None
                
                competitors = comp.get("competitors", [])
                if len(competitors) < 2:
                    return None
                
                home = competitors[0]
                away = competitors[1]
                
                home_team = home.get("team", {})
                away_team = away.get("team", {})
                
                # Get ALL stats from competitors
                home_stats = home.get("statistics", [])
                away_stats = away.get("statistics", [])
                
                # Get records
                home_records = home.get("records", [])
                away_records = away.get("records", [])
                
                # Get leaders (top players)
                home_leaders = home.get("leaders", [])
                away_leaders = away.get("leaders", [])
                
                # Get match events (for soccer)
                details = comp.get("details", [])
                events_list = []
                
                for d in details:
                    team_ref = d.get("team", {}).get("id", "")
                    team_abbrev = ""
                    for comppetitor in competitors:
                        if comppetitor.get("team", {}).get("id") == team_ref:
                            team_abbrev = comppetitor.get("team", {}).get("abbreviation", "")
                            break
                    
                    athlete = d.get("athletesInvolved", [{}])[0] if d.get("athletesInvolved") else {}
                    player_name = athlete.get("shortName", athlete.get("displayName", "")) if athlete else ""
                    
                    events_list.append({
                        "type": d.get("type", {}).get("text", ""),
                        "clock": d.get("clock", {}).get("displayValue", ""),
                        "team": team_abbrev,
                        "player": player_name,
                        "is_goal": d.get("scoringPlay", False),
                        "is_yellow": d.get("yellowCard", False),
                        "is_red": d.get("redCard", False),
                    })
                
                return {
                    "id": event.get("id", ""),
                    "home": home_team.get("abbreviation", ""),
                    "away": away_team.get("abbreviation", ""),
                    "home_name": home_team.get("displayName", ""),
                    "away_name": away_team.get("displayName", ""),
                    "home_score": home.get("score", "-"),
                    "away_score": away.get("score", "-"),
                    "status": comp.get("status", {}).get("type", {}).get("description", ""),
                    "detail": comp.get("status", {}).get("type", {}).get("detail", ""),
                    "venue": comp.get("venue", {}).get("fullName", ""),
                    "sport": sport,
                    "events": events_list,
                    "home_stats": home_stats,
                    "away_stats": away_stats,
                    "home_records": home_records,
                    "away_records": away_records,
                    "home_leaders": home_leaders,
                    "away_leaders": away_leaders,
                }
            
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None

    async def close(self):
        await self.site_client.aclose()
        await self.core_client.aclose()
        await self.now_client.aclose()
