"""Поиск возможных дублей по названиям объектов из разных СМ."""
import re
from collections import defaultdict
from dataclasses import dataclass

# В СМ встречаются и латинские буквы, и кириллица в одном госномере.
PLATE_LETTERS = str.maketrans('ABEKMHOPCTYX', 'АВЕКМНОРСТУХ')
_LETTER = '[АВЕКМНОРСТУХ]'
_SEP = r'[.\s-]*'
_PAIR = rf'{_LETTER}{_SEP}{_LETTER}'
# Автомобиль, спецтехника, прицеп. Слитное написание с маркой вроде
# КамАЗО905АН допускаем для обычного компактного автомобильного номера.
_PLATE = re.compile(
    rf'((?<![А-ЯЁA-Z0-9])(?:{_LETTER}{_SEP}[0-9]{{3}}{_SEP}{_PAIR}'
    rf'|[0-9]{{4}}{_SEP}{_PAIR}|{_PAIR}{_SEP}[0-9]{{4}})'
    rf'|{_LETTER}[0-9]{{3}}{_LETTER}{{2}})'
    # Регион может идти через пробел, слэш, в скобках или перед RUS.
    # Суффикс клиента вроде _2216 не должен давать регион 221.
    r'(?:[./\s_-]*\(?([0-9]{2,3})(?![0-9])|(?![А-ЯЁA-Z0-9]))'
)


def normalize(value):
    return re.sub(r'[\s_-]+', ' ', (value or '').upper()).strip()


def plates(name):
    text = name.upper().translate(PLATE_LETTERS)
    for match in _PLATE.finditer(text):
        yield re.sub(r'[.\s-]+', '', match[1]), match[2] or ''


@dataclass
class DuplicateGroup:
    ids: frozenset
    plate: str = ''
    name: str = ''
    missing_region: bool = False

    @property
    def reason(self):
        if self.plate and self.name:
            return 'Госномер и название'
        return 'Госномер' if self.plate else 'Название'


class ObjectDuplicates:
    """На входе пары (id, название) доступных объектов на абонентке."""

    def __init__(self, rows):
        by_plate = defaultdict(lambda: defaultdict(set))
        by_name = defaultdict(set)
        for pk, name in rows:
            key = normalize(name)
            if not any(char.isalnum() for char in key):
                continue
            by_name[key].add(pk)
            for core, region in plates(name):
                by_plate[core][region].add(pk)

        # Одинаковые составы по двум признакам показываем одной группой.
        groups = {}
        for core, regions in by_plate.items():
            unknown = regions.pop('', set())
            # Если номер в одном названии повторен, предпочитаем полный.
            unknown.difference_update(*regions.values())
            # При двух известных регионах запись без региона можно сверить
            # с каждым отдельно, но она не объединяет разные полные номера.
            for region, known in (regions or {'': set()}).items():
                ids = frozenset(known | unknown)
                if len(ids) > 1:
                    groups[ids] = DuplicateGroup(ids, core + region, missing_region=bool(unknown))
        for name, members in by_name.items():
            if len(members) > 1:
                ids = frozenset(members)
                groups.setdefault(ids, DuplicateGroup(ids)).name = name

        self.groups = list(groups.values())
        self.ids = {pk for group in self.groups for pk in group.ids}
