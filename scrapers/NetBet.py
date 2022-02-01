import requests
from typing import List
from datetime import datetime

from modules.bet_errors import SportNotImplementedError
from modules.bet_types import Bet


class NetBet:
    def __init__(self):
        self._sport_to_function = {
            "football": self._get_football_quotes,
            "tennis": self._get_tennis_quotes,
            "basketball": self._get_basketball_quotes,
        }

        self._sport_id_to_name = {
            0: "football",
            2: "basketball",
            5: "tennis",
        }
        self._base_api_url = "https://scommesse1.netbet.it"

    def _parse_sport(self, sport_id: int, main_market_id: int) -> List[Bet]:
        r = requests.get(
            f"{self._base_api_url}/XSportDatastore/getMenuLiveGenerale?systemCode=NETBET&lingua=IT&hash=&sportId={sport_id}"
        ).json()
        countries = r["sps"][0]["cts"]
        bets = []

        for country in countries:
            for division in country["tns"]:
                for match in division["el"]:
                    name = match["dsl"]["IT"].replace(" - ", " v ")
                    date = datetime.strptime(match["ts"], "%Y%m%d %H:%M:%S")
                    quotes = []
                    for market in match["scs"]:
                        if market["cs"] == main_market_id:
                            for quote in market["eqs"]:
                                quotes.append(quote["q"] / 100)
                            break

                    b = Bet(name, quotes, date, "", self._sport_id_to_name[sport_id], "netbet")
                    if b.check_integrity():
                        bets.append(b) # TODO: Parse link
        return bets

    def _get_football_quotes(self) -> List[Bet]:
        return self._parse_sport(0, 3)

    def _get_tennis_quotes(self) -> List[Bet]:
        return self._parse_sport(5, 2)

    def _get_basketball_quotes(self) -> List[Bet]:
        return self._parse_sport(2, 110)

    def get_quotes(self, sport: str) -> List[Bet]:
        if sport not in self._sport_to_function:
            raise SportNotImplementedError(f"Sport {sport} is not implemented")

        return self._sport_to_function[sport]()


if __name__ == '__main__':
    netbet = NetBet()
    bets = netbet.get_quotes("tennis")
    print(len(bets))
    for bet in bets:
        if "nishioka" in bet.name.lower():
            print(bet)
