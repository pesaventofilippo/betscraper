'''Questo è il file principale del progetto'''
from modules import *


def main() -> None:
    '''Questo è il main del progetto'''
    # ? Creo un oggetto WilliamHill
    wh: WilliamHill = WilliamHill()
    bw: Bwin = Bwin()
    # ? Creo un oggetto MarathonBet
    mb: MarathonBet = MarathonBet()
    bf: BetFair = BetFair()
    gd: GiocoDigitale = GiocoDigitale()
    nb: NetBet = NetBet()
    bf_quotes: list[Bet] = bf.get_quotes('football')
    wh_quotes: list[Bet] = wh.get_quotes('football')
    bw_quotes: list[Bet] = bw.get_quotes('football')
    mb_quotes: list[Bet] = mb.get_quotes('football')
    gd_quotes: list[Bet] = gd.get_quotes('football')
    nb_quotes: list[Bet] = nb.get_quotes('football')

    affine = get_affine([bw_quotes, mb_quotes, nb_quotes, gd_quotes, bf_quotes, wh_quotes])

    # for e in [wh_quotes, mb_quotes, gd_quotes, nb_quotes]:
    #     for i in e:
    #         if "mchale" in i.name.lower():
    #             print(i)

    print(len(affine))
    for a in affine:
        print(f"--------------------{len(a)}----------------------------------")
        for i in a:
            print(f"{i}\n")
        print("-------------------------------------------------------------")
    # matches = get_matches(wh_quotes, mb_quotes)
    # for aff in affine:
    #     print("------------------------------------------------------")
    #     for i, bet in enumerate(aff):
    #         print(f"Bet {i + 1}:")
    #         print(bet)
    #     print("------------------------------------------------------")
    # print(len(affine))
    profitous = get_profitous_matches(affine)
    print(len(profitous))
    for x in profitous:
        print("Profit opportunity:")
        for i in x:
            print(i)
        print("------------------------------------------------------")
    # print(len(affine), len(matches))
    return


if __name__ == '__main__':
    main()
