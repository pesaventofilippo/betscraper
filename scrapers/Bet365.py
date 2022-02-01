"""Questo modulo gestisce lo scraping delle scommesse da Bet365."""
from time import sleep as wait
from datetime import datetime, date

from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options as ChromeOptions

from modules.bet_types import Bet
from modules.bet_errors import SportNotImplementedError


class Bet365:
    def __init__(self) -> None:
        """Questa funzione inizializza il driver"""
        options = ChromeOptions()
        options.add_argument('--headless')
        options.page_load_strategy = "none"
        chrome_prefs = {}
        options.experimental_options["prefs"] = chrome_prefs
        chrome_prefs["profile.default_content_settings"] = {"images": 2}
        chrome_prefs["profile.managed_default_content_settings"] = {"images": 2}

        self.serv = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=self.serv, options=options)
    
    def get_quotes(self, sport: str) -> list[Bet]:
        """Questa funzione raccoglie le quotazioni da Bet365"""
        sport_to_fun: dict(str, function) = {
            'tennis': self.get_tennis_quotes,
            'football': self.get_football_quotes,
            'basketball': self.get_basketball_quotes,
        }
        if sport not in sport_to_fun:
            raise SportNotImplementedError(f"Lo sport {sport} non è supportato")
        return sport_to_fun[sport]()
    
    def get_tennis_quotes(self) -> list[Bet]:
        """Questa funzione raccoglie le scommesse di tennis da Bet365"""
        return []
    
    def get_football_quotes(self) -> list[Bet]:
        """Questa funzione raccoglie le scommesse di calcio da Bet365"""
        self.driver.get("https://www.bet365.it/?_h=HvU4gSX5fOxtOJSlMHMohw%3D%3D#/AC/B1/C1/D1002/G40/I1/Q1/F^24/")
        wait(1.25)
        sections = WebDriverWait(self.driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.suf-CompetitionMarketGroup")))
        wait(1.25)
        quotes: list[Bet] = []
        self.driver.execute_script("Array.from(document.getElementsByClassName('suf-CompetitionMarketGroup suf-CompetitionMarketGroup-collapsed')).forEach((it)=>{it.click();})")
        sections = WebDriverWait(self.driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.suf-CompetitionMarketGroup")))
        for section in sections:
            bets_infos = section.find_elements(By.CLASS_NAME, "rcl-ParticipantFixtureDetails_LhsContainerInner")
            names: list[str] = ["" for _ in range(len(bets_infos))]
            dates: list[datetime] = [None for _ in range(len(bets_infos))]
            errors: list[bool] = [False for _ in range(len(bets_infos))]
            for idx, bet_info in enumerate(bets_infos):
                try:
                    orario: str = bet_info.find_element(By.CLASS_NAME, "pi-CouponParticipantClockInPlay_GameTimerWrapper").text
                    if orario[2] == ':':
                        errors[idx] = True # ? Se è un evento live, lo considero un errore da togliere dalla lista
                except:
                    try:
                        orario: str = bet_info.find_element(By.CLASS_NAME, "rcl-ParticipantFixtureDetails_BookCloses").text
                        # Converto un orario in una data sapendo che il giorno è il giorno di oggi
                        orario = orario.split()[1]
                        data_finale: datetime = datetime.strptime(orario, '%H:%M')
                        data_finale = data_finale.replace(year=date.today().year, month=date.today().month, day=date.today().day)
                        # Se adesso è più tardi di data_finale, allora data_finale non si riferisce ad oggi ma a domani
                        if datetime.today() > data_finale:
                            data_finale = data_finale.replace(year=date.today().year, month=date.today().month, day=date.today().day + 1)
                        dates[idx] = data_finale
                    except:
                        errors[idx] = True
                        pass
            for idx, bet_info in enumerate(bets_infos):
                if errors[idx]: continue
                try:
                    names_wrapper = bet_info.find_element(By.CLASS_NAME, "rcl-ParticipantFixtureDetails_TeamNames")
                    names_elements = names_wrapper.find_elements(By.CLASS_NAME, "rcl-ParticipantFixtureDetailsTeam_TeamName")
                    final_name: str = ""
                    for name in names_elements: final_name += name.text + " "
                    names[idx] = final_name.strip()
                except:
                    errors[idx] = True
                    pass
            # suf-MarketOddsExpand gl-Market_General gl-Market_General-topborder gl-Market_General-pwidth15-5
            odds_columns = section.find_elements(By.CSS_SELECTOR, "div.suf-MarketOddsExpand")
            odds: list[list[float]] = [[0.0 for _ in range(len(odds_columns))] for _ in range(len(bets_infos))]
            for col_idx, column in enumerate(odds_columns):
                odds_list: list[float] = [float(col.text if col.text != '' else "0.0") for col in column.find_elements(By.CLASS_NAME, "sgl-ParticipantOddsOnly80_Odds")]
                for i in range(len(odds_list)):
                    odds[i][col_idx] = odds_list[i]
                    if odds[i][col_idx] > -0.1 and odds[i][col_idx] < 0.1:
                        errors[i] = True
            for i in range(len(names)):
                if errors[i]: continue
                quotes.append(Bet(names[i], odds[i], dates[i], 'NOLINK', 'football', "Bet365"))
        return quotes
        
    def get_basketball_quotes(self) -> list[Bet]:
        """Questa funzione raccoglie le scommesse di basket da Bet365"""
        return []
    
    def __del__(self) -> None:
        """Questa funzione chiude il driver"""
        self.driver.close()


def main() -> None:
    """Questa è la funzione principale che gestisce lo scraping dei dati da Bet365"""
    starttime: datetime = datetime.now().microsecond
    b3: Bet365 = Bet365()
    quotes: list[Bet] = b3.get_quotes('football')
    endtime: datetime = datetime.now().microsecond
    for quote in quotes:
        print("------------------------------------------------------")
        print(quote)
        print("Token: ", end="")
        quote.print_token()
        print("------------------------------------------------------")
    print(f"Tempo impiegato: {str(endtime - starttime)}")
    return


if __name__ == '__main__':
    main()
