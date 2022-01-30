from modules.bet_errors import SportNotImplementedError, TokenNotFoundError
from modules.bet_types import Bet
from urllib.parse import urlencode
from typing import List
import requests
from datetime import datetime, timedelta
import re


class Bwin:
    def __init__(self):
        self._sport_to_function = {
            "football": self._get_football_quotes,
            # "basketball": self._get_basketball_quotes, # Il basket non funziona al momento per via di alcune differenze nei dati passati
            "tennis": self._get_tennis_quotes,
        }
        self._user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/83.0.4103.116 Safari/537.36"
        self._r = requests.Session()
        self._base_api_url = "https://cds-api.bwin.it/"
        self._sport_id_to_name = {
            4: "football",
            5: "tennis",
            7: "basketball",
        }

    def _get_token(self) -> str:
        r = re.compile(r"x-bwin-accessid=([A-Za-z0-9]+)&")
        body = self._r.get("https://sports.bwin.it/it/sports/", headers={"User-Agent": self._user_agent}).text

        token = r.findall(body)

        if len(token) == 0:
            raise TokenNotFoundError("Can't find token")

        return token[0]

    def _make_api_request(self, *path, **query) -> dict:
        query["x-bwin-accessid"] = self._get_token()
        query["from"] = query.get("ffrom", "")
        del query["ffrom"]

        url = self._base_api_url + "/".join(path) + "?" + urlencode(query)
        body = self._r.get(url, headers={"User-Agent": self._user_agent, "Host": "cds-api.bwin.it"}).json()
        return body

    def _parse_sport(self, sport_id: int) -> dict:
        now = datetime.now()
        ret = self._make_api_request(
            "bettingoffer",
            "fixtures",
            lang="it",
            country="IT",
            userCountry="IT",
            fixtureTypes="Standard",
            state="Latest",
            offerMapping="Filtered",
            offerCategories="Gridable",
            fixtureCategories="Gridable,NonGridable,Other,Specials,Outrights",
            sportIds=sport_id,
            regionIds="",
            competitionIds="",
            skip=0,
            take=10000,
            sortBy="Tags",
            ffrom=(now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:00.000Z"),
            to=(now + timedelta(hours=23)).strftime("%Y-%m-%dT%H:%M:00.000Z"),
        )

        return ret

    def _get_football_quotes(self) -> List[Bet]:
        ret = self._parse_sport(4)
        bets = []
        for fixture in ret["fixtures"]:
            quotes = []
            name = fixture["name"]["value"]
            startTime = datetime.strptime(fixture["startDate"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=1)
            for market in fixture["optionMarkets"]:
                if market["isMain"]:
                    for option in market["options"]:
                        quotes.append(float(option["price"]["odds"]))

            b = Bet(name, quotes, startTime, "", "football","giocodigitale")
            if b.check_integrity():
                bets.append(b)
        return bets

    def _get_tennis_quotes(self) -> List[Bet]:
        ret = self._parse_sport(5)
        bets = []
        for fixture in ret["fixtures"]:
            quotes = []
            name = fixture["name"]["value"]
            startTime = datetime.strptime(fixture["startDate"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=1)
            for market in fixture["games"]:
                if market["isMain"]:
                    for option in market["results"]:
                        quotes.append(option["odds"])
            b = Bet(name, quotes, startTime, "", "tennis","giocodigitale")
            if b.check_integrity():
                bets.append(b)
        return bets

    def _get_basketball_quotes(self) -> List[Bet]:
        return self._parse_sport(7)

    def get_quotes(self, sport: str) -> List[Bet]:
        if sport not in self._sport_to_function:
            raise SportNotImplementedError(f"Sport {sport} is not implemented")

        return self._sport_to_function[sport]()


if __name__ == '__main__':
    bwin = Bwin()
    bets = bwin.get_quotes("football")
    print(len(bets))
    for bet in bets:
        if "Sampdoria" in bet.name:
            print(bet)
