from modules.bet_errors import SportNotImplementedError
from datetime import datetime, timedelta
from modules.bet_types import Bet
from bs4 import BeautifulSoup
import bs4.element
import requests


class BetFair:
    def __init__(self):
        self._sport_to_function = {
            'football': self._get_football_quotes,
            'tennis': self._get_tennis_quotes,
            'basketball': self._get_basketball_quotes
        }

        self._base_url = 'https://www.betfair.it'

    def _get_names(self, element: bs4.element.Tag):
        return [name.text.replace("•", "").replace("@", "").strip() for name in
                element.find_all('span', {'class': 'team-name'})]

    def _get_odds(self, element: bs4.element.Tag):
        correct_market = element.find_all('div', {'class': 'details-market'})[-1]
        return [float(odd.text.strip()) for odd in correct_market.find_all('a', {'class': 'com-bet-button'})]

    def _get_link(self, element: bs4.element.Tag):
        return self._base_url + element.find('a', {'class': 'event-link'})['href'].strip()

    def _get_date(self, element: bs4.element.Tag):
        date = element.find('span', {'class': 'date'})

        if not date:
            # Se date è null significa che il match è già iniziato, lo flaggiamo assegnando una data corrispondente
            # alla unix epoch
            return datetime.utcfromtimestamp(0)

        return datetime.now() + timedelta(minutes=int(date.get("data-countdown", "0")))

    def _parse_sport(self, url: str, sport_name: str):
        r = requests.get(url).text
        soup = BeautifulSoup(r, 'html.parser')
        bets = []
        matches = soup.find_all('li', {"class": "market-avb"})

        for match in matches:
            name = " v ".join(self._get_names(match))
            try:
                odds = self._get_odds(match)
            except:
                continue
            link = self._get_link(match)
            date = self._get_date(match)

            # Ignoriamo i match che sono già iniziati, flaggati con una data corrispondente alla unix epoch
            if date == datetime(1970, 1, 1):
                continue

            # Ignora il match se le scommesse sono disabilitate
            b = Bet(name, odds, date, link, sport_name, "1X2", "betfair")

            if b.check_integrity():
                bets.append(b)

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
    for quote in bf.get_quotes('football'):
        print(quote)
