import bs4.element
from datetime import datetime
from typing import List
from modules.bet_types import Bet
from modules.bet_errors import SportNotImplementedError
import requests
from bs4 import BeautifulSoup


class MarathonBet:
    def __init__(self):
        self._sport_to_function = {
            "tennis": self._scrape_tennis,
            "football": self._scrape_football,
            "basketball": self._scrape_basketball,
            "esports": self._scrape_esports
        }

        self._base_url = "https://www.marathonbet.it"

    def _get_quotes(self, element: bs4.element.Tag) -> List[float]:
        quotes = element.find_all("td", {"class": "price"})
        return [float(quote.text.strip()) for quote in quotes]

    def _get_names(self, element: bs4.element.Tag) -> List[str]:
        names = element.find_all("a", {"class": "member-link"})
        return [name.text.replace(',', '').strip() for name in names]

    def _get_link(self, element: bs4.element.Tag) -> str:
        names = element.find("a", {"class": "member-link"})
        return names["href"].strip()

    def _get_date(self, element: bs4.element.Tag) -> datetime:
        text_date = element.find("td", {"class": "date"}).text.strip()
        now = datetime.now()
        if text_date[2] == ":":
            text_date = now.strftime("%d %b ") + text_date

        date = datetime.strptime(text_date, "%d %b %H:%M")
        if date.month < now.month:
            date = date.replace(year=now.year + 1)
        else:
            date = date.replace(year=now.year)
        
        return date

    def _request_page(self, link: str) -> str:
        has_next_page = True
        page = -1
        full_body = ""

        while has_next_page:
            page += 1
            r = requests.get(link + f"?page={page}&pageAction=getPage", cookies=dict(timezone="CET")).json()
            body = r[0]["content"]
            has_next_page = r[1]["val"]
            full_body += body

        return full_body

    def _scrape_sport(self, body: str, sport: str) -> list[Bet]:
        soup = BeautifulSoup(body, "html.parser")
        matches = soup.find_all("div", {"class": "coupon-row"})
        result = []

        for match in matches:
            names = self._get_names(match)
            quotes = self._get_quotes(match)
            date = self._get_date(match)
            link = self._base_url + self._get_link(match)
            b = Bet(f"{names[0]} v {names[1]}", quotes, date, link, sport, "marathonbet")

            if b.check_integrity():
                result.append(b)

        return result

    def _scrape_football(self):
        bd = self._request_page("https://www.marathonbet.it/en/popular/Football+-+11")
        return self._scrape_sport(bd, "football")

    def _scrape_tennis(self):
        bd = self._request_page("https://www.marathonbet.it/en/popular/Tennis+-+2398")
        return self._scrape_sport(bd, "tennis")

    def _scrape_basketball(self):
        bd = self._request_page("https://www.marathonbet.it/en/popular/Basketball+-+6")
        return self._scrape_sport(bd, "basketball")

    def _scrape_esports(self):
        bd = self._request_page("https://www.marathonbet.it/en/betting/e-Sports+-+1895085")
        return self._scrape_sport(bd, "esports")

    def get_quotes(self, sport: str) -> List[Bet]:
        if sport not in self._sport_to_function:
            raise SportNotImplementedError("Sport not supported")

        return self._sport_to_function[sport]()

    # def __del__(self):
    #     self._driver.close()


if __name__ == '__main__':
    mb = MarathonBet()
    quotes = mb.get_quotes("football")
    print(len(quotes))
    for quote in quotes:
        if quote.start_time.hour == 12 and quote.start_time.minute == 00:
            print(quote)
