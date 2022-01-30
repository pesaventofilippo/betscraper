'''Questo modulo gestisce lo scraping delle scommesse da William Hills.'''
from time import sleep as wait
from datetime import datetime, date
from bet_types import Bet
from bet_errors import SportNotImplementedError
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC



class WilliamHill:
    '''Questa è la classe che gestisce lo scraping dei dati da William Hill'''

    def __init__(self) -> None:
        '''Questo è il costruttore della classe WilliamHill'''
        self.serv = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=self.serv)

    def get_quotes(self, sport: str) -> list[Bet]:
        '''Questa funzione raccoglie le quotazioni da William Hills'''
        sport_to_fun: dict(str, function) = {
            'tennis': self.get_tennis_quotes,
            'football': self.get_football_quotes,
            'basketball': self.get_basketball_quotes,
        }
        if sport not in sport_to_fun:
            raise SportNotImplementedError(f"Lo sport {sport} non è supportato")
        return sport_to_fun[sport]()

    def get_tennis_quotes(self) -> list[Bet]:
        '''Questa funzione raccoglie le quotazioni da William Hills per tennis'''
        self.driver.get('https://sports.williamhill.it/betting/it-it/tennis/matches/competition/future')
        wait(0.5)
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
        bets_list = WebDriverWait(self.driver, 10).until(
            EC.visibility_of_any_elements_located((By.CLASS_NAME, 'event')))
        parsed_list: list[Bet] = []
        for bet in bets_list:
            start_time: str = bet.find_element(By.TAG_NAME, 'time').text
            start_time = '-'.join([str(date.today().year), start_time])
            for key,value in months_it_to_en.items(): start_time = start_time.replace(key, value)
            parsed_datetime: datetime = datetime.strptime(start_time, '%Y-%d %b %H:%M')
            bet_name: list = bet.find_elements(By.CLASS_NAME, 'btmarket__link-name')
            odds: list = bet.find_elements(By.CLASS_NAME, 'betbutton__odds')
            link: str = bet.find_element(By.CLASS_NAME, 'btmarket__name--featured').get_attribute('href')
            name: str = bet_name[0].text + " " + bet_name[1].text
            if len(odds) < 2 or odds[0].text == '' or odds[1].text == '' or name == '': continue
            parsed_list.append(Bet(name, [odds[0].text, odds[1].text], parsed_datetime, link))
        return parsed_list

    def get_football_quotes(self) -> list[Bet]:
        '''Questa funzione raccoglie le quotazioni da William Hills per football'''
        # ? Ora raccolgo tutti i bet, che sono i settimanali + quelli tra 7+ giorni,
        tabs: list[str] = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'future']
        # tabs: list[str] = ['today']
        def get_tab_matches(tab: str) -> list[Bet]:
            '''Questa funzione raccoglie tutti i match da una tab specifica'''
            self.driver.get(
                f'https://sports.williamhill.it/betting/it-it/football/matches/competition/{tab}/esito-finale-1x2')
            wait(0.5)
            sections = WebDriverWait(self.driver, 10).until(EC.visibility_of_any_elements_located(
                (By.XPATH, '//div[contains(@data-test-id, "CollapsibleContent")]')))
            last_date: str = ""
            parsed_matches: list[Bet] = []
            # ? Dobbiamo riscrivere il mese da italiano ad inglese all'interno di last_date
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
            for section in sections:
                first_head = section.find_element(By.CLASS_NAME, "sp-o-market--heading")
                last_date = first_head.find_element(By.CLASS_NAME, "sp-o-market__header-clock").text
                for key, value in months_it_to_en.items(): last_date = last_date.replace(key, value)
                last_date = ':'.join([last_date, str(date.today().year)])
                while True:
                    try:
                        sibling = first_head.find_element(By.XPATH, 'following-sibling::*')
                        time: str = sibling.find_element(By.CLASS_NAME, "sp-o-market__clock__time").text
                        link: str = sibling.find_elements(By.TAG_NAME, 'a')[0].get_attribute('href')
                        name: str = sibling.find_element(By.CLASS_NAME, "sp-betName").text
                        odds: list = sibling.find_elements(By.CLASS_NAME, "sp-betbutton")
                        odd_values: list[str] = []
                        for odd in odds: odd_values.append(odd.find_element(By.TAG_NAME, "span").text)
                        parsed_datetime: datetime = datetime.strptime(
                            ('-'.join([last_date, time])).split(',')[1].strip(),
                            '%d %b:%Y-%H:%M'
                        )
                        # ? Se arriva fino a qui senza eccezioni allora è una scommessa, quindi la salvo
                        if len(odd_values) > 0 and name != '' and time != '' and last_date != '':
                            parsed_matches.append(Bet(name, odd_values, parsed_datetime, link))
                        first_head = sibling
                    except:
                        try:
                            # ? Se si entra qua può essere perchè non ci sono più scommesse o perchè è un header
                            new_date = sibling.find_element(By.CLASS_NAME, "sp-o-market__header-clock").text
                            # ? Si tratta di un header, quindi raccolgo la nuova data e passo avanti
                            if new_date != '': last_date = new_date
                            for key, value in months_it_to_en.items(): last_date = last_date.replace(key, value)
                            last_date = ':'.join([last_date, str(date.today().year)])
                            first_head = sibling
                        except:
                            # ? Se si entra qui significa che sono finite tutte le scommesse
                            break
            return parsed_matches

        parsed_list: list[Bet] = []
        for tab in tabs: parsed_list += get_tab_matches(tab)
        return parsed_list

    def get_basketball_quotes(self) -> list[Bet]:
        '''Questa funzione raccoglie le quotazioni da William Hills per basketball'''
        return []

    def __del__(self) -> None:
        '''Questo è il distruttore della classe WilliamHill'''
        self.driver.close()


def main() -> None:
    '''Questa è la funzione principale che gestisce lo scraping dei dati da William Hill'''
    wh: WilliamHill = WilliamHill()
    quotes: list[Bet] = wh.get_quotes('tennis')
    for quote in quotes: print(quote)
    return


if __name__ == '__main__':
    main()
