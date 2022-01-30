'''Questo è il file principale del progetto'''
from modules import *

def main() -> None:
    '''Questo è il main del progetto'''
    # ? Creo un oggetto WilliamHill
    bw: Bwin = Bwin()
    # ? Creo un oggetto MarathonBet
    mb: MarathonBet = MarathonBet()
    bf: BetFair = BetFair()
    gd: GiocoDigitale = GiocoDigitale()
    nb: NetBet = NetBet()
    wh_quotes: list[Bet] = bw.get_quotes('football')
    mb_quotes: list[Bet] = mb.get_quotes('football')
    # bf_quotes: list[Bet] = bf.get_quotes('football')
    gd_quotes: list[Bet] = gd.get_quotes('football')
    nb_quotes: list[Bet] = nb.get_quotes('football')

    assert len(wh_quotes) >= 1
    assert len(mb_quotes) >= 1
    affine = get_affine([wh_quotes, mb_quotes, gd_quotes, nb_quotes])
    # matches = get_matches(wh_quotes, mb_quotes)
    for aff in affine:
        print("------------------------------------------------------")
        for i, bet in enumerate(aff):
            print(f"Bet {i+1}:")
            print(bet)
        print("------------------------------------------------------")
    print(len(affine))
    profitous = get_profitous_matches(affine)
    print(len(profitous))
    # print(len(affine), len(matches))
    return

if __name__ == '__main__':
    main()
