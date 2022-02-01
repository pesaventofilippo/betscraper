"""Questo modulo gestisce lo scraping delle scommesse da William Hills."""
from time import sleep as wait
from datetime import datetime, date, timedelta

from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options as ChromeOptions

from modules.bet_types import Bet
from modules.bet_errors import SportNotImplementedError


class WilliamHill:
    """Questa è la classe che gestisce lo scraping dei dati da William Hill"""

    def __init__(self) -> None:
        """Questo è il costruttore della classe WilliamHill"""
        options = ChromeOptions()
        options.add_argument('--headless')
        options.page_load_strategy = "none"
        chrome_prefs = {}
        options.experimental_options["prefs"] = chrome_prefs
        chrome_prefs["profile.default_content_settings"] = {"images": 2}
        chrome_prefs["profile.managed_default_content_settings"] = {"images": 2}

        self.serv = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=self.serv, options=options)

    def _underscore_it_month_to_en(self, text: str) -> str:
        """Questa funzione converte i mesi in inglese"""
        months_it_to_en: dict(str, str) = {
            'gen': 'Jan',
            'feb': 'Feb',
            'mar': 'Mar',
            'apr': 'Apr',
            'mag': 'May',
            'giu': 'Jun',
            'lug': 'Jul',
            'ago': 'Aug',
            'set': 'Sep',
            'ott': 'Oct',
            'nov': 'Nov',
            'dic': 'Dec',
        }
        for key, value in months_it_to_en.items(): text = text.replace(key, value)
        return text
    
    def _capitalized_it_month_to_en(self, text: str) -> str:
        """Questa funzione converte i mesi in inglese"""
        months_it_to_en: dict(str, str) = {
            'Gen': 'Jan',
            'Mag': 'May',
            'Giu': 'Jun',
            'Lug': 'Jul',
            'Ago': 'Aug',
            'Set': 'Sep',
            'Ott': 'Oct',
            'Dic': 'Dec',
        }
        for key, value in months_it_to_en.items(): text = text.replace(key, value)
        return text

    def get_quotes(self, sport: str) -> list[Bet]:
        """Questa funzione raccoglie le quotazioni da William Hills"""
        sport_to_fun: dict(str, function) = {
            'tennis': self.get_tennis_quotes,
            'football': self.get_football_quotes,
            'basketball': self.get_basketball_quotes,
        }
        if sport not in sport_to_fun:
            raise SportNotImplementedError(f"Lo sport {sport} non è supportato")
        return sport_to_fun[sport]()

    def get_tennis_quotes(self) -> list[Bet]:
        """Questa funzione raccoglie le quotazioni da William Hills per tennis"""
        # markets: list[str] = ['headlinemarket', 'set-betting', '1st-set-betting', 'total-match-games', 'game-handicap-betting', 'number-of-sets-in-match']
        markets: list[str] = ['headlinemarket']
        bet_markets: dict(str, str) = {
            'headlinemarket': 'HM',
            'set-betting': 'SB',
            '1st-set-betting': '1SB',
            'total-match-games': 'TMG',
            'game-handicap-betting': 'GHB',
            'number-of-sets-in-match': 'NSIM',
        }
        # ! TODO: Controllare che funzionino tutte, da valutare se salvarsi l'eta del total-match-games per matchare meglio
        bets_list: list[Bet] = []
        def get_market_matches(market: str) -> list[Bet]:
            """Questa funzione raccoglie le quotazioni da William Hills per tennis, dato un mercato"""
            self.driver.get(f'https://sports.williamhill.it/betting/it-it/tennis/matches/competition/today/{market[0]}')
            wait(0.5)
            events = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_any_elements_located((By.CLASS_NAME, 'event')))
            parsed_list: list[Bet] = []
            for event in events:
                try:
                    date: str = event.get_attribute('data-startdatetime')
                    parsed_date: datetime = datetime.strptime(date.split('+')[0], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=1)
                    name: str = event.find_elements(By.CLASS_NAME, "btmarket__link-name")[1].text
                    odds_buttons: list = event.find_elements(By.TAG_NAME, "button")
                    link: str = event.find_element(By.TAG_NAME, "a").get_attribute('href')
                    odds: list[float] = []
                    odd_err: bool = False
                    for odd in odds_buttons:
                        if odd.text == '': odd_err = True
                    if odd_err: continue
                    for odd in odds_buttons: odds.append(float(odd.text))
                    if len(odds) < 2 or name == '': continue
                    if Bet(name, odds, parsed_date, link, 'tennis', bet_markets[market], 'WilliamHill').check_integrity():
                        parsed_list.append(Bet(name, odds, parsed_date, link, 'tennis', bet_markets[market], 'WilliamHill'))
                except:
                    pass
            return parsed_list
        for market in markets: bets_list += get_market_matches(market)
        return bets_list

    def get_football_quotes(self) -> list[Bet]:
        """Questa funzione raccoglie le quotazioni da William Hills per football"""
        # ? Ora raccolgo tutti i bet, che sono i settimanali + quelli tra 7+ giorni,
        # tabs: list[str] = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'future']
        tabs: list[str] = ['today']
        markets: list[str] = ['esito-finale-1x2',
                            'segneranno-entrambe-le-squadre',
                            'overunder-05-goal',
                            'overunder-15-goal',
                            'overunder-25-goal',
                            'overunder-35-goal',
                            'doppia-chance',
                            '1-tempo-overunder-05-goal',
                            '1-tempo-overunder-15-goal']
        bet_markets: dict(str, str) = {
            'esito-finale-1x2': '1X2',
            'segneranno-entrambe-le-squadre': 'SES',
            'overunder-05-goal': 'OU05',
            'overunder-15-goal': 'OU15',
            'overunder-25-goal': 'OU25',
            'overunder-35-goal': 'OU35',
            'doppia-chance': 'DC',
            '1-tempo-overunder-05-goal': '1TOU05',
            '1-tempo-overunder-15-goal': '1TOU15',
        }
        def get_tab_matches(day: str, market: str = 'esito-finale-1x2') -> list[Bet]:
            """Questa funzione raccoglie tutti i match da una tab specifica"""
            self.driver.get(
                f'https://sports.williamhill.it/betting/it-it/football/matches/competition/{day}/{market}')
            wait(0.5)
            sections = WebDriverWait(self.driver, 10).until(EC.visibility_of_any_elements_located(
                (By.XPATH, '//div[contains(@data-test-id, "CollapsibleContent")]')))
            last_date: str = ""
            parsed_matches: list[Bet] = []
            for section in sections:
                first_head = section.find_element(By.CLASS_NAME, "sp-o-market--heading")
                last_date = first_head.find_element(By.CLASS_NAME, "sp-o-market__header-clock").text
                last_date = self._capitalized_it_month_to_en(last_date)
                last_date = ':'.join([last_date, str(date.today().year)])
                while True:
                    try:
                        sibling = first_head.find_element(By.XPATH, 'following-sibling::*')
                        time: str = sibling.find_element(By.CLASS_NAME, "sp-o-market__clock__time").text
                        link: str = sibling.find_elements(By.TAG_NAME, 'a')[0].get_attribute('href')
                        name: str = sibling.find_element(By.CLASS_NAME, "sp-betName").text
                        odds: list = sibling.find_elements(By.CLASS_NAME, "sp-betbutton")
                        odd_values: list[float] = []
                        odd_err: bool = False
                        for odd in odds:
                            if odd.find_element(By.TAG_NAME, 'span').text == '': odd_err = True
                        if odd_err: continue
                        for odd in odds: odd_values.append(float(odd.find_element(By.TAG_NAME, "span").text))
                        parsed_datetime: datetime = datetime.strptime(
                            ('-'.join([last_date, time])).split(',')[1].strip(),
                            '%d %b:%Y-%H:%M'
                        )
                        # ? Se arriva fino a qui senza eccezioni allora è una scommessa, quindi la salvo
                        if len(odd_values) > 0 and name != '' and time != '' and last_date != '':
                            if Bet(name, odd_values, parsed_datetime, link, 'football', bet_markets[market], 'WilliamHill').check_integrity():
                                parsed_matches.append(Bet(name, odd_values, parsed_datetime, link, 'football', bet_markets[market], 'WilliamHill'))
                        first_head = sibling
                    except:
                        try:
                            # ? Se si entra qua può essere perchè non ci sono più scommesse o perchè è un header
                            new_date = sibling.find_element(By.CLASS_NAME, "sp-o-market__header-clock").text
                            # ? Si tratta di un header, quindi raccolgo la nuova data e passo avanti
                            if new_date != '': last_date = new_date
                            last_date = self._capitalized_it_month_to_en(last_date)
                            last_date = ':'.join([last_date, str(date.today().year)])
                            first_head = sibling
                        except:
                            # ? Se si entra qui significa che sono finite tutte le scommesse
                            break
            return parsed_matches

        parsed_list: list[Bet] = []
        for tab in tabs: parsed_list += get_tab_matches(tab, 'esito-finale-1x2')
        return parsed_list

    def get_basketball_quotes(self) -> list[Bet]:
        """Questa funzione raccoglie le quotazioni da William Hills per basketball"""
        self.driver.get("https://sports.williamhill.it/betting/it-it/pallacanestro/matches/competition/today")
        wait(0.5)
        events = WebDriverWait(self.driver, 10).until(EC.visibility_of_any_elements_located(
            (By.CLASS_NAME, "event")))
        parsed_list: list[Bet] = []
        for event in events:
            try:
                market: str = 'TAT' # ? Testa A Testa
                date: str = event.get_attribute('data-startdatetime')
                parsed_date: datetime = datetime.strptime(date.split('+')[0], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=1)
                name: str = event.find_elements(By.CLASS_NAME, "btmarket__link-name")[1].text
                odds_buttons: list = event.find_elements(By.TAG_NAME, "button")
                try:
                    _ = odds_buttons.find_elements(By.CLASS_NAME, "selectionhandicap")
                    market = 'TAT-H' # ? Testa A Testa Handicap Live
                except:
                    pass
                link: str = event.find_element(By.TAG_NAME, "a").get_attribute('href')
                odds: list[float] = []
                odd_err: bool = False
                for odd in odds_buttons:
                    if odd.text == '': odd_err = True
                if odd_err: continue
                for odd in odds_buttons: odds.append(float(odd.text))
                if len(odds) < 2 or name == '': continue
                # TODO: Implementare il mercato nei Bet...
                if Bet(name, odds, parsed_date, link, 'basketball', market, 'WilliamHill').check_integrity():
                    parsed_list.append(Bet(name, odds, parsed_date, link, 'basketball', market, 'WilliamHill'))
            except:
                pass
        return parsed_list

    def __del__(self) -> None:
        """Questo è il distruttore della classe WilliamHill"""
        self.driver.close()


def main() -> None:
    """Questa è la funzione principale che gestisce lo scraping dei dati da William Hill"""
    wh: WilliamHill = WilliamHill()
    quotes: list[Bet] = wh.get_quotes('football')
    for quote in quotes:
        print("------------------------------------------------------")
        print(quote)
        print("Token: ", end="")
        quote.print_token()
        print("------------------------------------------------------")
    return


if __name__ == '__main__':
    main()
