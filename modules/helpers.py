def it_month_to_en(text: str, capitalized: bool=True) -> str:
    months: dict[str, str] = {
        'Gen': 'Jan',
        'Feb': 'Feb',
        'Mar': 'Mar',
        'Apr': 'Apr',
        'Mag': 'May',
        'Giu': 'Jun',
        'Lug': 'Jul',
        'Ago': 'Aug',
        'Set': 'Sep',
        'Ott': 'Oct',
        'Nov': 'Nov',
        'Dic': 'Dec'
    }
    for key, value in months.items():
        key = key if capitalized else key.lower()
        text = text.replace(key, value)
    return text
