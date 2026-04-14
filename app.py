"""
app.py - Aplicación simple del Teletexto Deportivo
"""

import asyncio
from api import SportsAPI
from ui import Renderer, Pages


class App:
    def __init__(self):
        self.api = SportsAPI()
        self.renderer = Renderer()
        self.current_page = "100"
        self.subpage = 1
        self.live_events = []
        self.standings = {}
        self.news = []
        self.selected_match = None
        self.match_details = None
        self.current_league = ""
        self.future_events = []  # Track which league we're viewing

    async def run(self):
        self.renderer.print_banner()
        self.renderer.print_loading("Cargando datos...")
        
        await self.load_data()
        
        while True:
            try:
                self.render_current_page()
                user_input = await self.get_input()
                
                if user_input == "q":
                    break
                elif user_input == "h":
                    self.current_page = "100"
                    self.subpage = 1
                    self.current_league = ""
                    self.match_details = None
                    self.selected_match = None
                elif user_input == "b":
                    # Go back to main menu or sport menu
                    if self.current_page.startswith("3") and len(self.current_page) == 3:
                        self.current_page = "300"
                    elif self.current_page.startswith("4") and len(self.current_page) == 3:
                        self.current_page = "400"
                    else:
                        self.current_page = "100"
                    self.subpage = 1
                    self.match_details = None
                    self.selected_match = None
                elif user_input == "r":
                    await self.load_data()
                elif user_input == "+":
                    if self.current_page == "200":
                        per_page = 10
                        total = max(1, (len(self.live_events) + per_page - 1) // per_page)
                        if self.subpage < total:
                            self.subpage += 1
                elif user_input == "-":
                    if self.subpage > 1:
                        self.subpage -= 1
                elif user_input.isdigit():
                    num = int(user_input)
                    
                    # On main menu: navigate to page
                    if self.current_page == "100":
                        page_num = user_input.zfill(3)
                        if page_num in ["100", "200", "300", "400", "700"]:
                            self.current_page = page_num
                            self.subpage = 1
                            continue
                    
                    # On match list page: select match
                    if self.current_page in ["200", "301", "302", "303", "304", "305", "306", "307", "401"]:
                        if self.current_page == "200":
                            events = self.live_events
                            page_idx = (self.subpage - 1) * 10
                            league = ""
                        else:
                            league_map = {
                                "301": "LaLiga", "302": "Premier League", "303": "Bundesliga",
                                "304": "Serie A", "305": "Ligue 1", "306": "Champions League",
                                "307": "Europa League", "401": "NBA"
                            }
                            league = league_map.get(self.current_page, "")
                            events = [e for e in self.live_events if e.get("league") == league]
                            page_idx = 0
                        
                        idx = page_idx + num - 1
                        if 0 <= idx < len(events):
                            m = events[idx]
                            self.selected_match = m
                            self.match_details = await self.api.get_match_details(m['id'], m['league_slug'], m['sport'])
                            continue
                    
                    # Go to selected page
                    page_num = user_input.zfill(3)
                    self.current_page = page_num
                    self.subpage = 1
                        
            except KeyboardInterrupt:
                break
            except Exception as e:
                self.renderer.print_error(str(e))
                await asyncio.sleep(1)
        
        await self.api.close()

    async def load_data(self):
        results = await asyncio.gather(
            self.api.get_live_events(),
            self.api.get_standings("LaLiga"),
            self.api.get_standings("Premier League"),
            self.api.get_standings("Bundesliga"),
            self.api.get_standings("Serie A"),
            self.api.get_standings("Ligue 1"),
            self.api.get_news(10),
            self.api.get_future_events(7),
            return_exceptions=True
        )
        
        self.live_events = results[0] if isinstance(results[0], list) else []
        self.standings["LaLiga"] = results[1] if isinstance(results[1], list) else []
        self.standings["Premier League"] = results[2] if isinstance(results[2], list) else []
        self.standings["Bundesliga"] = results[3] if isinstance(results[3], list) else []
        self.standings["Serie A"] = results[4] if isinstance(results[4], list) else []
        self.standings["Ligue 1"] = results[5] if isinstance(results[5], list) else []
        self.news = results[6] if isinstance(results[6], list) else []
        self.future_events = results[7] if isinstance(results[7], list) else []

    def render_current_page(self):
        # Set current league for back button
        if self.current_page.startswith("30") and self.current_page != "300":
            self.current_league = self.current_page
        elif self.current_page.startswith("40") and self.current_page != "400":
            self.current_league = self.current_page
        
        page = Pages.get(self.current_page)
        if page:
            page(self.renderer, self, self.api)
        else:
            Pages.page_not_found(self.renderer, self, self.current_page)

    async def get_input(self):
        try:
            return input().strip().lower()
        except:
            return "q"
