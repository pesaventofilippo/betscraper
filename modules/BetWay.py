import re
import time
from time import sleep as wait
from datetime import datetime, date, timedelta

from selenium.webdriver.remote.webelement import WebElement

from modules.bet_types import Bet
from modules.bet_errors import SportNotImplementedError
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BetWay:
    def __init__(self):
        self._sport_to_function = {
            "football": self._get_football_quotes,
            "tennis": self._get_tennis_quotes,
            "basketball": self._get_basketball_quotes,
        }

    def _get_odds(self, element: WebElement):
        try:
            return [float(o.text.replace(",", ".")) for o in element.find_elements(By.CLASS_NAME, 'odds')]
        except ValueError:
            return []

    def _get_sport_quotes(self, sport: str):
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
        driver.get(f"https://betway.it/it/sports/lve/{sport if sport != 'football' else 'soccer'}")
        collapsable: WebElement = WebDriverWait(driver, 5).until(
            EC.visibility_of_any_elements_located((By.CLASS_NAME, 'inplayScreenContent')))[0]

        try:
            driver.find_element(By.CLASS_NAME, 'cookiePolicyAcceptButton').click()
        except:
            pass

        collapsable.find_elements(By.CLASS_NAME, 'contentSelectorItem')[1].click()
        time.sleep(1)
        for col in collapsable.find_elements(By.CLASS_NAME, 'collapsableHeader'):
            if col.get_attribute("collapsed") == "true":
                col.click()

        for col in collapsable.find_elements(By.CLASS_NAME, 'collapsableHeader'):
            if col.get_attribute("collapsed") == "true":
                col.click()

        bets = []

        for day in collapsable.find_elements(By.CLASS_NAME, 'collapsableContent'):
            date = re.findall(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day.get_attribute("data-container"))[0]
            for match in day.find_elements(By.CLASS_NAME, 'oneLineEventItem'):
                t = f"{date} {match.find_element(By.CLASS_NAME, 'oneLineDateTime').text}"
                name_element = match.find_element(By.CLASS_NAME, 'scoreboardInfoNames')
                link = name_element.get_attribute("href")
                name = name_element.text.replace("-", "v ")
                odds = self._get_odds(match)
                b = Bet(name, odds, datetime.strptime(t, "%Y-%m-%d %H:%M"), link, sport, "BetWay")
                if b.check_integrity():
                    bets.append(b)

        driver.close()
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

    # def __del__(self):
    #     self._driver.close()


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
