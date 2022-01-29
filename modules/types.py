from dataclasses import dataclass


@dataclass
class Bet:
    '''Questa è la classe che implementa l'oggetto della singola scommessa'''
    name: str
    odds: list
    start_time: str
    link: str

    def __str__(self) -> str:
        '''Questo metodo ritorna una stringa che rappresenta l'oggetto'''
        return str(f"Bet: [{self.name}, {' : '.join(self.odds)}] Starting at: {self.start_time}\n{self.link}")

    def print_bet(self) -> None:
        '''Questo metodo stampa l'oggetto'''
        print(str(self))
