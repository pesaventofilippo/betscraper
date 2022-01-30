'''Questo modulo gestisce tutti i metodi utilitari per manipolare gli oggetti della classe Bet'''
from modules.bet_types import Bet
from datetime import datetime
from Levenshtein import distance, ratio


def affinity(first: Bet, second: Bet) -> float:
    """Questa funzione ritorna un valore di affinità tra due oggetti della classe Bet"""
    if first != second: return 0.0  # ? Se hanno date diverse, o sport diversi, è impossibile sia un match
    if first == second: return 1.0  # ? Se sono identici, sono un match
    aff: float = 0.2
    first_token: list[str] = first.get_token()
    second_token: list[str] = second.get_token()
    first_token_len: int = len(first_token)
    second_token_len: int = len(second_token)
    # * Prima di tutto controlliamo quanti token sono uguali
    uguali: int = 0
    for tk1 in range(first_token_len):
        for tk2 in range(second_token_len):
            if ratio(first_token[tk1], second_token[tk2]) > 0.8:
                uguali += 1
    aff += uguali / ((first_token_len + second_token_len) / 2)
    return min(aff, 1.0)


def get_affine(total_bets: list[list[Bet]]):
    affine_dict = {}
    affine = []
    checked = []
    bets = []

    for x in total_bets:
        for y in x:
            bets.append(y)

    for i in range(len(bets) - 1):
        if i in checked: continue
        for j in range(i, len(bets)):
            if bets[i].website == bets[j].website: continue
            if j in checked: continue
            if affinity(bets[i], bets[j]) > .7:
                checked.append(j)
                if not affine_dict.get(i):
                    affine_dict[i] = [bets[i], bets[j]]
                else:
                    affine_dict[i].append(bets[j])

    for key in affine_dict:
        affine.append(affine_dict[key])
    return affine


def get_matches(first: list[Bet], second: list[Bet]) -> list:
    """Questa funzione ritorna una lista di coppie di oggetti della classe Bet che sono match"""
    if len(first) == 0 or len(second) == 0: return []
    matches: list = []
    for bet1 in first:
        affinities: list = []
        for bet2 in second:
            affinities.append((bet2, affinity(bet1, bet2)))
        # if len(affinities)
        match = max(affinities, key=lambda x: x[1])
        if match[1] < 0.7: continue
        matches.append([bet1, match[0]])
    return matches


def get_matches_general(bets_lists: list[list[Bet]]) -> list:
    """Questa funzione ritorna una lista di coppie di oggetti della classe Bet che sono match"""
    for bets in bets_lists:
        if len(bets) == 0: bets_lists.remove(bets)
    if len(bets_lists) < 2: return []

    return


def money(quotes):
    money = []
    for x in quotes:
        money.append(x.money)


def get_profitous_matches(bets: list[list[Bet]]) -> list:
    """Questa funzione ritorna una lista di n-uple di Bet profittevoli con profitto massimo"""
    result = []
    for similar_bets in bets:
        optimal_bets = []
        for idx in range(len(similar_bets[0].odds)):
            optimal_bets.append(max(similar_bets, key=lambda x: x.odds[idx]))
        print(sum(1 / optimal_bets[x].odds[x] for x in range(len(optimal_bets))))
        print([optimal_bets[x].odds[x] for x in range(len(optimal_bets))])
        if sum(1 / optimal_bets[x].odds[x] for x in range(len(optimal_bets))) < 1:
            result.append(optimal_bets)
    return result


def main() -> None:
    """Questo è un metodo di prova delle funzionalità di questo modulo"""
    bet: Bet = Bet('Nishioka  Yoshihito v Stricker  Dominic Stephan', [1.2, 2.5], datetime(2020, 1, 1, 0, 0, 0), 'link', 'football',
                   'WilliamHill')
    bet2: Bet = Bet('Yoshihito Nishioka (JPN) - Denis Istomin (UZB)', [1.4, 1.8], datetime(2020, 1, 1, 0, 0, 0), 'link', 'football', 'WilliamHill')
    print("BetVSBet2: ", affinity(bet, bet2))
    print("Bet2VSBet3: ", affinity(bet2, bet3))
    return


if __name__ == '__main__':
    main()
