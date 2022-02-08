import bs4
import requests
from bs4 import BeautifulSoup, element
from datetime import datetime, timedelta

from modules.bet_types import Bet
from modules.bet_errors import SportNotImplementedError


class BetFair:
    def __init__(self):
        self._sport_to_function = {
            'football': self._get_football_quotes,
            'tennis': self._get_tennis_quotes,
            'basketball': self._get_basketball_quotes
        }

        self._base_url = 'https://www.betfair.it'

        self._football_other_mkts = [
            self._base_url + '/sport/football?marketType=OVER_UNDER_05',
            self._base_url + '/sport/football?marketType=OVER_UNDER_15',
            self._base_url + '/sport/football?marketType=OVER_UNDER_25',
            self._base_url + '/sport/football?marketType=OVER_UNDER_35',
            self._base_url + '/sport/football?marketType=OVER_UNDER_45',
        ]

    def _get_names(self, element: element.Tag):
        return [name.text.replace("•", "").replace("@", "").strip() for name in
                element.find_all('span', {'class': 'team-name'})]

    def _get_odds(self, element: element.Tag, idx: int = -1):
        correct_market = element.find_all('div', {'class': 'details-market'})[idx]
        return [float(odd.text.strip()) for odd in correct_market.find_all('a', {'class': 'com-bet-button'})]

    def _get_link(self, element: element.Tag):
        return self._base_url + element.find('a', {'class': 'event-link'})['href'].strip()

    def _get_basketball_uo_value(self, element: element.Tag):
        correct_market = element.find_all('span', {'class': 'ui-no-sign'})[-1]
        return correct_market.text.strip()

    def _get_date(self, element: element.Tag):
        date = element.find('span', {'class': 'date'})

        if not date:
            # Se date è null significa che il match è già iniziato, lo flaggiamo assegnando una data corrispondente
            # alla unix epoch
            return datetime.utcfromtimestamp(0)

        return datetime.now() + timedelta(minutes=int(date.get("data-countdown", "0")))

    def _parse_tennis_uo(self, link: str, name: str, date: datetime) -> list[Bet]:
        bets = []
        page = requests.get(link)
        soup = BeautifulSoup(page.text, 'html.parser')

        for market in soup.find_all('div', {'class': 'mod-minimarketview'}):
            mkt_name = market.find('span', {'class': 'title'}).text.strip().lower()
            if "game totali nel match" not in mkt_name:
                continue

            mkt_data = market.find_all("li", {"class": "runner-item"})

            if len(mkt_data) != 2:
                continue

            n = "UO" + mkt_name.split(" ")[-1].replace(",", "")
            quotes = []

            for quote in mkt_data:
                quotes.append(float(quote.find("span", {"class": "ui-runner-price"}).text.strip()))
            quotes.reverse()

            b = Bet(name, quotes, date, link, "tennis", n, "betfair")

            if b.check_integrity():
                bets.append(b)

        return bets

    def _parse_football_uo(self, other_markets: list[str]) -> list[Bet]:
        if len(other_markets) == 0:
            return []

        bets = []

        for market in other_markets:
            r = requests.get(market).text
            soup = BeautifulSoup(r, 'html.parser')
            matches = soup.find_all('li', {"class": "market-avb"})
            mkt_name = "UO" + market.split("_")[-1]
            for match in matches:
                name = " v ".join(self._get_names(match))
                try:
                    odds = self._get_odds(match, 0)
                    odds.reverse()
                except:
                    continue
                link = self._get_link(match)
                date = self._get_date(match)

                b = Bet(name, odds, date, link, "football", mkt_name, "betfair")
                if b.check_integrity():
                    bets.append(b)

        return bets

    def _parse_basketball_uo(self, link) -> list[Bet]:
        bets = []

        r = requests.get(link).text
        soup = BeautifulSoup(r, 'html.parser')
        matches = soup.find_all('li', {"class": "market-avb"})
        for match in matches:
            name = " v ".join(self._get_names(match))
            try:
                odds = self._get_odds(match, 0)
                mkt_name = "UO" + self._get_basketball_uo_value(match).replace(",", "")
                odds.reverse()
            except:
                continue

            link = self._get_link(match)
            date = self._get_date(match)

            b = Bet(name, odds, date, link, "football", mkt_name, "betfair")
            if b.check_integrity():
                bets.append(b)

        return bets

    def _parse_sport(self, url: str, sport_name: str):
        r = requests.get(url).text
        soup = BeautifulSoup(r, 'html.parser')
        bets = []
        matches = soup.find_all('li', {"class": "market-avb"})

        if sport_name == "football":
            bets.extend(self._parse_football_uo(self._football_other_mkts))
        elif sport_name == "basketball":
            bets.extend(self._parse_basketball_uo(url))

        for match in matches:
            name = " v ".join(self._get_names(match))
            try:
                odds = self._get_odds(match)
            except:
                continue
            link = self._get_link(match)
            date = self._get_date(match)

            # Ignora il match se le scommesse sono disabilitate
            b = Bet(name, odds, date, link, sport_name, "1X2", "betfair")

            if b.check_integrity():
                bets.append(b)

            if sport_name == "tennis":
                bets.extend(self._parse_tennis_uo(link, name, date))

        return bets

    def _get_football_quotes(self):
        base_url = 'https://www.betfair.it/sport/football'
        return self._parse_sport(base_url, "football")

    def _get_tennis_quotes(self):
        base_url = 'https://www.betfair.it/sport/tennis'
        return self._parse_sport(base_url, "tennis")

    def _get_basketball_quotes(self):
        base_url = 'https://www.betfair.it/sport/basketball'
        return self._parse_sport(base_url, "basketball")

    def get_quotes(self, sport: str):
        if sport not in self._sport_to_function:
            raise SportNotImplementedError("Sport not implemented")

        return self._sport_to_function[sport]()


if __name__ == '__main__':
    bf = BetFair()
    football = bf.get_quotes('tennis')
    for f in football:
        print(f)
    # tennis = bf.get_quotes('tennis')
    # basketball = bf.get_quotes('basketball')
    # print(len(football), len(tennis), len(basketball))
    # for x in tennis[:20]:
    #     print(x)
