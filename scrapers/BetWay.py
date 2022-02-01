import re, time
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webelement import WebElement
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

from modules.bet_types import Bet
from modules.bet_errors import SportNotImplementedError


class BetWay:
    def __init__(self):
        self._sport_to_function = {
            "football": self._get_football_quotes,
            "tennis": self._get_tennis_quotes,
            "basketball": self._get_basketball_quotes,
        }

        self._options = ChromeOptions()
        # self._options.add_argument('--headless')
        self._options.add_argument('--start-maximized')
        chrome_prefs = dict()
        chrome_prefs["profile.default_content_settings"] = {"images": 2}
        chrome_prefs["profile.managed_default_content_settings"] = {"images": 2}
        self._options.experimental_options["prefs"] = chrome_prefs
        self._driver: webdriver.Chrome = None

        self._markets = {
            "football": ["1X2", "", "OU1.5", "OU2.5", "OU3.5"],  # uso "" per ignorare il mercato
            "tennis": ["1X2"],
            "basketball": ["1X2", "VI"],
        }

    def _get_odds(self, element: WebElement):
        try:
            return [float(o.text.replace(",", ".")) for o in element.find_elements(By.CLASS_NAME, 'odds')]
        except ValueError:
            return []

    def _get_sport_quotes(self, sport: str):
        if self._driver is not None:
            self._driver.close()

        self._driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=self._options)
        self._driver.get(f"https://betway.it/it/sports/lve/{sport if sport != 'football' else 'soccer'}")
        time.sleep(.5)
        collapsable: WebElement = WebDriverWait(self._driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, 'inplayScreenContent')))[0]  # inplayScreenContent

        time.sleep(1)
        self._driver.find_element(By.CLASS_NAME, 'cookiePolicyAcceptButton').click()

        collapsable.find_elements(By.CLASS_NAME, 'contentSelectorItem')[1].click()
        time.sleep(1)

        for _ in range(2):
            for col in collapsable.find_elements(By.CLASS_NAME, 'collapsableHeader'):
                if col.get_attribute("collapsed") == "true":
                    col.click()

        bets = []

        for market_id, market in enumerate(self._markets[sport]):
            if market == "":
                continue

            if market_id != 0:
                self._driver.execute_script("window.scrollTo(0, 0)")
                collapsable.find_element(By.CLASS_NAME, "dropdownSelectedOption").click()
                collapsable.find_elements(By.CLASS_NAME, "dropdownItem")[market_id].click()
                time.sleep(.2)

            for day in collapsable.find_elements(By.CLASS_NAME, 'collapsableContent'):
                date = re.findall(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day.get_attribute("data-container"))[0]
                for match in day.find_elements(By.CLASS_NAME, 'oneLineEventItem'):
                    t = f"{date} {match.find_element(By.CLASS_NAME, 'oneLineDateTime').text}"
                    name_element = match.find_element(By.CLASS_NAME, 'scoreboardInfoNames')
                    link = name_element.get_attribute("href")
                    name = name_element.text.replace("-", "v ")
                    odds = self._get_odds(match)
                    b = Bet(name, odds, datetime.strptime(t, "%Y-%m-%d %H:%M"), link, sport, market, "BetWay")
                    if b.check_integrity():
                        bets.append(b)

        self._driver.close()
        return bets

    def _get_football_quotes(self):
        return self._get_sport_quotes("football")

    def _get_tennis_quotes(self):
        return self._get_sport_quotes("tennis")

    def _get_basketball_quotes(self):
        return self._get_sport_quotes("basketball")

    def get_quotes(self, sport: str):
        if sport not in self._sport_to_function:
            raise SportNotImplementedError("Sport not implemented")
        return self._sport_to_function[sport]()


if __name__ == '__main__':
    betway = BetWay()
    try:
        quotes = betway.get_quotes("football")
    except Exception as e:
        print(e)
        quotes = betway.get_quotes("football")

    print(len(quotes))
    for q in quotes:
        print(q)
