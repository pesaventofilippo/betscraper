import json

from modules.bet_errors import SportNotImplementedError
from modules.bet_types import Bet
from typing import List
import requests
from datetime import datetime


class NetBet:
    def __init__(self):
        self._sport_to_function = {
            "football": self._get_football_quotes,
            "tennis": self._get_tennis_quotes,
            "basketball": self._get_basketball_quotes,
        }

        self._sport_id_to_name = {
            1: "football",
            2: "basketball",
            5: "tennis",
        }

        self._sport_id_to_agg = {
            1: [1, 8],
            2: [5, 661],
            5: [269, 270]
        }

        self._sport_id_to_mkt_id = {
            2: 110,
            1: 3,
            5: 2,
        }

        self._base_api_url = "https://scommesse1.netbet.it/XSportDatastore"
        self._base_url = "https://scommesse.netbet.it/"

    def _get_events(self, sport_id: int):
        r = requests.get(
            f"{self._base_api_url}/getMenuPrematch?systemCode=NETBET&lingua=IT&hash=&sportId={sport_id}"
        ).json()

        bets = []
        for sport in r["sps"]:
            if sport_id != sport["id"]:
                continue

            for serie in sport["cts"]:
                serie_id = serie["id"]
                for event in serie["tns"]:
                    event_id = event["id"]

                    parsed_bets = self._get_matches(sport_id, serie_id, event_id)  # , event["ags"])
                    bets.extend(parsed_bets)
        return bets

    def _parse_ou_quotes(self, name: str, start_time: datetime, agg_id: int, scs: list[dict], sport_id: int):
        bets = []
        if agg_id == self._sport_id_to_agg[sport_id][0]:
            return self._parse_quotes(sport_id, name, start_time, self._sport_id_to_mkt_id[sport_id], scs)

        for quote in scs:
            h = str(quote["h"] // 10).zfill(2)
            odds = [x["q"] / 100 for x in quote["eqs"]]
            b = Bet(name, odds, start_time, "", self._sport_id_to_name[sport_id], "OU" + h, "netbet")
            if b.check_integrity():
                bets.append(b)

        return bets

    def _parse_quotes(self, sport_id: int, name: str, start_time: datetime, mkt_id: int, scs: list[dict]):
        bets = []
        for quote in scs:
            if quote["cs"] != mkt_id:
                continue
            odds = [x["q"] / 100 for x in quote["eqs"]]
            b = Bet(name, odds, start_time, "", self._sport_id_to_name[sport_id], "1X2", "netbet")
            if b.check_integrity():
                bets.append(b)

        return bets

    def _get_matches(self, sport_id: int, serie_id: int, event_id: int):
        matches = []
        agg = self._sport_id_to_agg[sport_id]
        for ag in agg:
            r = requests.get(
                f"{self._base_api_url}/getTorneoCentrale?systemCode=NETBET&lingua=IT&hash=&sportId={sport_id}&categoryId={serie_id}&tournamentId={event_id}&idAggregata={ag}"
            )

            try:
                r = r.json()
            except:
                return []

            for match in r["avs"]:
                start_time = datetime.strptime(match["ts"], "%Y%m%d %H:%M:%S")
                name = match["dsl"]["IT"]
                j = json.loads(match["seo"])

                try:
                    link = self._base_url + j["NETBET"]["IT"]
                except TypeError:
                    link = self._base_url

                quotes = self._parse_ou_quotes(name, start_time, ag, match["scs"], sport_id)
                for q in quotes:
                    q.link = link
                matches.extend(quotes)

        return matches

    def _get_football_quotes(self) -> List[Bet]:
        return self._get_events(1)

    def _get_tennis_quotes(self) -> List[Bet]:
        return self._get_events(5)

    def _get_basketball_quotes(self) -> List[Bet]:
        return self._get_events(2)

    def get_quotes(self, sport: str) -> List[Bet]:
        if sport not in self._sport_to_function:
            raise SportNotImplementedError(f"Sport {sport} is not implemented")

        return self._sport_to_function[sport]()


if __name__ == '__main__':
    netbet = NetBet()
    bets = netbet.get_quotes("football")
    print(len(bets))
    for bet in bets[:200]:
        print(bet)
