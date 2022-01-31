from dataclasses import dataclass
from datetime import datetime, timedelta
import re

@dataclass
class Bet:
    """Classe che implementa l'oggetto della singola scommessa"""
    name: str
    odds: list
    start_time: datetime
    link: str
    sport: str

    # Mercati:
    # [TAT, TAT-H, 1X2, SES, OU05, OU15, OU25, OU35, DC, 1TOU05, 1TOU15, HM, SB, 1SB, TMG, GHB, NSIM] -> WilliamHill
    market: str
    website: str

    def __str__(self) -> str:
        """Questo metodo ritorna una stringa che rappresenta l'oggetto"""
        return str(f"Bet: [{self.name}, {' : '.join(map(str, self.odds))}] on Market: {self.market} | Starting at: {str(self.start_time)} from {self.website}\n{self.link}")

    def __eq__(self, other) -> bool:
        """Questo metodo ritorna True se i token sono uguali"""
        if type(other) is not Bet: raise TypeError("You can't compare a Bet with a different type")
        return (self.get_token() == other.get_token() and not self.__ne__(other))

    def __ne__(self, other) -> bool:
        """Questo metodo ritorna True se i token sono diversi"""
        return ((not self._check_similar_datetimes(other)) or self.sport != other.sport or self.market != other.market)

    def _check_similar_datetimes(self, other) -> bool:
        """"Questo metodo ritorna True se le date/orari delle due partite sono simili"""
        return (self.start_time < other.start_time + timedelta(minutes=30)
                and self.start_time > other.start_time - timedelta(minutes=30))

    def check_integrity(self) -> bool:
        """Questo metodo controlla l'integrità dell'oggetto"""
        return (len(self.get_token()) > 1
                and len(self.odds) > 1
                and self.start_time is not None
                and self.start_time > datetime.now()
                and self.link is not None
                and self.sport is not None
                and self.market is not None
                and self.website is not None
        )

    def print_bet(self) -> None:
        """Questo metodo stampa l'oggetto"""
        print(str(self))
    
    def get_token(self) -> list[str]:
        """"Questo metodo ritorna la lista di token associata all'oggetto Bet"""
        r = re.compile(r'\w\.')
        r1 = re.compile(r'\([A-Z]+\)')
        r2 = re.compile(r'\([^)]*\)')
        r3 = re.compile(r'[a-zA-Z]-[0-9]+')
        # remove all matches from the string
        tokens: list[str] = r.sub('', self.name.replace("/", " ")).lower()# ? "N.Djokovic v R.Nadal" -> ["djokovic", "v", "nadal"]
        tokens = r1.sub('', tokens)
        tokens = r2.sub('', tokens) # ? ["manchester", "united", "(u23)"] -> ["manchester", "united"]
        tokens = r3.sub('', tokens).split(" ") # ? ["manchester", "united", "u-23"] -> ["manchester", "united"]
        return list(filter(lambda x: len(x) > 3, tokens)) # ? ["djokovic", "v", "nadal"] -> ["djokovic", "nadal"]
    
    def print_token(self) -> None:
        """Questo metodo stampa i token"""
        print(self.get_token())
