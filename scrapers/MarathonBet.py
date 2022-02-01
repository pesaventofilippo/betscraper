import requests
from typing import List
from datetime import datetime
from bs4 import BeautifulSoup, element

from modules.bet_types import Bet
from modules.bet_errors import SportNotImplementedError


class MarathonBet:
    def __init__(self):
        self._sport_to_function = {
            "tennis": self._scrape_tennis,
            "football": self._scrape_football,
            "basketball": self._scrape_basketball,
            "esports": self._scrape_esports
        }

        self._sport_to_query = {
            "tennis": "Games",
            "football": "Goals",
            "basketball": "Points",
        }

        self._base_url = "https://www.marathonbet.it"
        self._alphabet = "abcdefghijklmnopqrstuvwxyz"

    def _get_quotes(self, element: element.Tag) -> List[float]:
        quotes = element.find_all("td", {"class": "price"})
        return [float(quote.text.strip()) for quote in quotes]

    def _get_names(self, element: element.Tag) -> List[str]:
        names = element.find_all("a", {"class": "member-link"})
        return [name.text.replace(',', '').strip() for name in names]

    def _get_link(self, element: element.Tag) -> str:
        names = element.find("a", {"class": "member-link"})
        return names["href"].strip()

    def _get_date(self, element: element.Tag) -> datetime:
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

    def _get_uo(self, link: str, nome: str, sport: str, start_time: datetime) -> list[Bet]:
        r = requests.get(link).text
        soup = BeautifulSoup(r, "html.parser")
        bets = []

        for tab in soup.find_all("div", {"class": "market-inline-block-table-wrapper"}):
            try:
                name = tab.find("table", {"class": "market-table-name"}).text.strip()
            except:
                print("Primo continue name")
                continue

            if name != "Total " + self._sport_to_query[sport]:
                print("Total " + self._sport_to_query[sport] + " != " + name)
                print("Secondo continue name")
                continue

            container = tab.find("table", {"class": ""})
            for odds in container.find_all("tr")[1:]:
                if odds.text.strip().lower() in self._alphabet:
                    break
                for row in odds.find_all("tr"):
                    odds = []
                    uo = ""
                    for cell in row.find_all("td"):
                        text = cell.text.strip()
                        odds.append(float(text.split(")")[1]))
                        uo = text[1:].split(")")[0].replace(".", "")

                    b = Bet(nome, odds, start_time, link, sport, "UO" + uo, "marathonbet")
                    if b.check_integrity():
                        bets.append(b)
                    else:
                        print(b)

        return bets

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

            try:
                quotes = self._get_quotes(match)
            except ValueError:
                continue

            date = self._get_date(match)
            link = self._base_url + self._get_link(match)
            b = Bet(f"{names[0]} v {names[1]}", quotes, date, link, sport, "1X2", "marathonbet")

            if b.check_integrity():
                result.append(b)

            # result.extend(self._get_uo(link, f"{names[0]} v {names[1]}", sport, date))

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
    # for quote in quotes:
    #     print(quote)
    print(len(quotes))
