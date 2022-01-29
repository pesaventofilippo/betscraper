from dataclasses import dataclass
from datetime import datetime


@dataclass
class Bet:
    '''Questa è la classe che implementa l'oggetto della singola scommessa'''
    name: str
    odds: list
    start_time: datetime
    link: str

    def __str__(self) -> str:
        '''Questo metodo ritorna una stringa che rappresenta l'oggetto'''
        return str(f"Bet: [{self.name}, {' : '.join(map(str, self.odds))}] Starting at: {str(self.start_time)}\n{self.link}")

    def print_bet(self) -> None:
        '''Questo metodo stampa l'oggetto'''
        print(str(self))
