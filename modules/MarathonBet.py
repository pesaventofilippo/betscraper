from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.wait import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
from typing import List
from modules.types import Bet
from modules.errors import SportNotImplementedError


class MarathonBet:
    def __init__(self):
        self._driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

        self._sport_to_function = {
            "tennis": self._scrape_tennis
        }

    def _get_quotes(self, element: WebElement) -> List[str]:
        quotes = element.find_elements(By.CLASS_NAME, "price")
        return [quote.text for quote in quotes]

    def _get_names(self, element: WebElement) -> List[str]:
        names = element.find_elements(By.CLASS_NAME, "member-link")
        return [name.text.replace(',', '') for name in names]

    def _get_link(self, element: WebElement) -> str:
        names = element.find_element(By.CLASS_NAME, "member-link")
        return names.get_property("href")

    def _get_date(self, element: WebElement) -> datetime:
        date = element.find_element(By.CLASS_NAME, "date").text.strip()

        if date[2] == ":":
            date = datetime.now().strftime("%d %b ") + date

        return datetime.strptime(date, "%d %b %H:%M")

    def _scrape_tennis(self) -> list[Bet]:
        self._driver.get("https://www.marathonbet.it/en/popular/Tennis+-+2398?interval=H24")
        matches = WebDriverWait(self._driver, 10).until(
            EC.visibility_of_all_elements_located((By.CLASS_NAME, "coupon-row"))
        )
        # matches = self._driver.find_elements(By.CLASS_NAME, "coupon-row")
        result = []
        # print("Matches: {}".format(len(matches)))

        for match in matches:
            names = self._get_names(match)
            quotes = self._get_quotes(match)
            date = self._get_date(match)
            link = self._get_link(match)
            result.append(Bet(f"{names[0]} v {names[1]}", quotes, date.strftime("%d/%m/%Y, %H:%M"), link))

            # result.append({
            #     "name_1": names[0].replace(",", "").split(" "),
            #     "name_2": names[1].replace(",", "").split(" "),
            #     "quote_1": quotes[0],
            #     "quote_2": quotes[1],
            #     "date": date,
            #     "link": link
            # })
        return result

    def _scrape_football(self):
        raise SportNotImplementedError("Football scraping is not implemented yet")

    def get_quotes(self, sport: str) -> List[dict]:
        if sport not in self._sport_to_function:
            raise SportNotImplementedError("Sport not supported")

        return self._sport_to_function[sport]()

    def __del__(self):
        self._driver.close()


if __name__ == '__main__':
    mb = MarathonBet()
    quotes = mb.get_quotes("tennis")
    print(len(quotes))
    for quote in quotes:
        print(quote)
