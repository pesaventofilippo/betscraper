import re, requests
from typing import List
from urllib.parse import urlencode, unquote
from datetime import datetime, timedelta

import bs4

from modules.bet_types import Bet
from modules.bet_errors import SportNotImplementedError, TokenNotFoundError


class Bwin:
    def __init__(self):
        self._sport_to_function = {
            "football": self._get_football_quotes,
            "basketball": self._get_basketball_quotes,
            # Il basket non funziona al momento per via di alcune differenze nei dati passati
            "tennis": self._get_tennis_quotes,
        }
        self._user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/83.0.4103.116 Safari/537.36"
        self._r = requests.Session()
        self._base_api_url = "https://cds-api.bwin.it/"
        self._base_website_url = "https://sports.bwin.it/it/sports/"
        self._sport_id_to_name = {
            4: "football",
            5: "tennis",
            7: "basketball",
        }

        self._sport_to_validate_function = {
            "football": self._validate_football,
            "tennis": lambda x: "quanti game verranno giocati nella partita" in x["name"]["value"].lower(),
            "basketball": lambda x: x["name"]["value"] == "Totale",
        }

    def _validate_football(self, market: bs4.Tag):
        x = self._convert_autistic_dict(market["parameters"])
        return x["Happening"] == "Goal" and x["MarketType"] == "Over/Under" and x[
            "Period"] == "RegularTime"

    def _convert_autistic_dict(self, autistic_dict: list) -> dict:
        new_dict = dict()
        for item in autistic_dict:
            new_dict[item["key"]] = item["value"]

        return new_dict

    def _get_token(self) -> str:
        r = re.compile(r"x-bwin-accessid=([A-Za-z0-9]+)&")
        body = self._r.get(self._base_website_url, headers={"User-Agent": self._user_agent}).text

        token = r.findall(body)

        if len(token) == 0:
            raise TokenNotFoundError("Can't find token")

        return token[0]

    def _make_api_request(self, *path, **query) -> dict:
        query["x-bwin-accessid"] = self._get_token()
        f = query.get("ffrom", "")

        if f:
            query["from"] = f
            del query["ffrom"]

        url = self._base_api_url + "/".join(path) + "?" + unquote(urlencode(query))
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

    def _parse_match(self, match_id: str) -> dict:
        ret = self._make_api_request(
            "bettingoffer",
            "fixture-view",
            lang="it",
            country="IT",
            userCountry="IT",
            offerMapping="All",
            scoreboardMode="Full",
            fixtureIds=match_id,
            state="Latest",
            includePrecreatedBetBuilder=False,
            supportVirtual=False
        )

        return ret

    def _get_other_markets(self, name: str, sport: str, match_id: str, startTime: datetime, validate_func,
                           quotes_parser, market_key: str, option_key: str):
        mkts = self._parse_match(match_id)
        bets = []

        for market in mkts["fixture"][market_key]:
            if validate_func(market):
                uo = "UO" + market[option_key][0]["name"]["value"].split(" ")[-1].replace(",", "")
                quotes = [quotes_parser(x) for x in market[option_key]]
                quotes.reverse()
                b = Bet(name, quotes, startTime, self._base_website_url + f"events/{match_id}", sport, uo, "bwin")
                if b.check_integrity():
                    bets.append(b)

        return bets

    def _get_quotes(self, sport: str, ret: dict, quotes_parser, market_key: str, option_key: str) -> List[Bet]:
        bets = []
        for fixture in ret["fixtures"]:
            match_id = fixture["id"]
            quotes = []
            name = fixture["name"]["value"]
            startTime = datetime.strptime(fixture["startDate"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=1)
            for market in fixture[market_key]:
                if market["isMain"]:
                    for option in market[option_key]:
                        quotes.append(quotes_parser(option))

            b = Bet(name, quotes, startTime, self._base_website_url + f"events/{match_id}", sport, "1X1", "bwin")
            if b.check_integrity():
                bets.append(b)
            bets.extend(
                self._get_other_markets(name, sport, match_id, startTime, self._sport_to_validate_function[sport],
                                        quotes_parser, market_key, option_key))
        return bets

    def _get_football_quotes(self) -> List[Bet]:
        ret = self._parse_sport(4)
        return self._get_quotes("football", ret, lambda x: x["price"]["odds"], "optionMarkets", "options")

    def _get_tennis_quotes(self) -> List[Bet]:
        ret = self._parse_sport(5)
        return self._get_quotes("tennis", ret, lambda x: x["odds"], "games", "results")

    def _get_basketball_quotes(self) -> List[Bet]:
        ret = self._parse_sport(7)
        return self._get_quotes("basketball", ret, lambda x: x["odds"], "games", "results")

    def get_quotes(self, sport: str) -> List[Bet]:
        if sport not in self._sport_to_function:
            raise SportNotImplementedError(f"Sport {sport} is not implemented")

        return self._sport_to_function[sport]()


def main():
    bwin = Bwin()
    quotes = bwin.get_quotes("basketball")
    print(len(quotes))
    for quote in quotes[:200]:
        print(quote)
    # bets = bwin.get_quotes("football")
    # print(len(bets))
    # for bet in bets:
    #     if "Sampdoria" in bet.name:
    #         print(bet)


if __name__ == '__main__':
    main()
