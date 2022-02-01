'''Questo è il file principale del progetto'''
from modules import *
from scrapers import *


def main() -> None:
    '''Questo è il main del progetto'''
    scrapers = [
        WilliamHill(),
        BetWay(),
        Bwin(),
        MarathonBet(),
        GiocoDigitale(),
        NetBet(),
        BetFair(),
        # Bet365(),
    ]

    quotes = []
    for scraper in scrapers:
        try:
            quotes.append(scraper.get_quotes("football"))
        except:
            quotes.append(scraper.get_quotes("football"))

    affine = get_affine(quotes)

    for a in affine:
        print(f"--------------------{len(a)}----------------------------------")
        for i in a:
            print(f"{i}\n")
        print("-------------------------------------------------------------")

    profitous = get_profitous_matches(affine)
    for x in profitous:
        print("Profit opportunity:")
        for i in x:
            print(i)
        print("------------------------------------------------------")
    print("Affini: ", len(affine))
    print("Profittevoli: ", len(profitous))
    return


if __name__ == '__main__':
    main()
