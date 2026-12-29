"""Выбор ТС для новой диагностики по данным БД2."""
from django.core.exceptions import ValidationError
from django.db.models.functions import Length
from django.utils import timezone

from .models import CaObjects, Devices

ACTIVE = 3
MIN_SHORT_IMEI = 6


def imei_candidates(imei):
    """Полное значение либо весь короткий номер объекта внутри IMEI терминала."""
    if not imei:
        return set()
    result = {imei}
    if imei.isascii() and imei.isdigit():
        # У 15-значного IMEI не более 55 вариантов. Сохраняем начальные нули.
        for start in range(len(imei) - MIN_SHORT_IMEI + 1):
            for end in range(start + MIN_SHORT_IMEI, len(imei) + 1):
                result.add(imei[start:end])
    return result


def system_name(system):
    return (system.mon_sys_name or '').strip() if system else ''


class DiagnosticVehicles:
    def __init__(self, device):
        self.device = device
        self.imei = (device.device_imei or '').strip()
        matches = []
        if self.imei:
            matches = list(
                CaObjects.objects.filter(imei__in=imei_candidates(self.imei))
                .select_related('sys_mon', 'object_status', 'contragent')
                .only('object_name', 'imei', 'sys_mon_object_id', 'sys_mon__mon_sys_name',
                      'object_status__status', 'contragent__ca_name')
                .order_by(Length('imei').desc(), 'object_name', 'pk')
            )
        # Показываем также архивные записи, даже если на абонентке только одно ТС.
        matches.sort(key=lambda obj: obj.object_status_id != ACTIVE)
        single = matches[0] if len(matches) == 1 else None
        self.automatic = single is not None and single.object_status_id == ACTIVE
        self.shared_imei = False
        if self.automatic and single.imei != self.imei:
            self.shared_imei = Devices.objects.filter(
                device_imei__contains=single.imei,
            ).exclude(pk=device.pk).exists()
            # Шесть цифр внутри длинного номера требуют подтверждения.
            self.automatic = not self.shared_imei and len(single.imei) > 6
        self.allow_unknown = not any(
            obj.imei == self.imei and obj.object_status_id == ACTIVE for obj in matches
        )
        # При появлении второго объекта или смене СМ старый выбор недействителен.
        prefix = 'auto-' if self.automatic else ''
        self.options = {}
        for obj in matches:
            key = f'{prefix}{obj.pk}:{obj.object_status_id}:{obj.sys_mon_id}:{obj.sys_mon_object_id}'
            if obj.imei != self.imei:
                key += f':{obj.imei}'
            self.options[key] = obj

    def systems(self):
        """Для показа в форме. При сохранении берем СМ из заново найденного объекта."""
        if not self.options:
            return {'': 'Не определена'}
        systems = {key: system_name(obj.sys_mon) or 'Не указана'
                   for key, obj in self.options.items()}
        if self.allow_unknown:
            systems['unknown'] = 'Не определена'
        return systems

    def choices(self):
        if not self.imei:
            return [('', 'У терминала не указан IMEI')]
        if not self.options:
            return [('', 'По IMEI объекты не найдены')]
        choices = []
        if not self.automatic:
            if len(self.options) > 1:
                prompt = 'Найдено несколько объектов. Выберите ТС'
            elif self.shared_imei:
                prompt = 'Короткий IMEI подходит нескольким терминалам. Проверьте ТС'
            elif next(iter(self.options.values())).object_status_id == ACTIVE:
                prompt = 'Совпала только часть IMEI. Подтвердите ТС'
            else:
                prompt = 'Нет ТС на абонентке. Выберите объект вручную'
            choices.append(('', prompt))
        for key, obj in self.options.items():
            status = obj.object_status.status if obj.object_status else 'Статус не указан'
            name = obj.object_name or 'Без названия'
            system = system_name(obj.sys_mon) or 'Система не указана'
            client = obj.contragent.ca_name if obj.contragent else None
            match = f'Точный IMEI {obj.imei}'
            if obj.imei != self.imei:
                match = f'Короткий IMEI {obj.imei}'
            if obj.contragent_id and self.device.contragent_id and obj.contragent_id != self.device.contragent_id:
                match += ' (другой клиент)'
            label = ' · '.join(filter(None, (name, system, status, client, match, f'ID {obj.pk}')))
            choices.append((key, label))
        if self.allow_unknown:
            choices.append(('unknown', 'Не удалось определить ТС'))
        return choices

    def snapshot(self, choice=''):
        if not choice and self.automatic:
            choice = next(iter(self.options))
        obj = self.options.get(choice)
        if not choice and self.options:
            raise ValidationError('Выберите ТС, с которого снят терминал.')
        if choice and obj is None and not (choice == 'unknown' and self.options and self.allow_unknown):
            raise ValidationError('Варианты ТС изменились. Проверьте выбор и сохраните еще раз.')

        data = {
            'captured_at': timezone.now().isoformat(),
            'imei': self.imei,
            'device_system': system_name(self.device.sys_mon),
            'device_system_id': self.device.sys_mon_id,
        }
        if obj is not None:
            data.update(
                object_id=obj.pk,
                object_imei=obj.imei,
                object_name=(obj.object_name or '').strip(),
                system_id=obj.sys_mon_id,
                system_name=system_name(obj.sys_mon),
                sys_mon_object_id=obj.sys_mon_object_id,
                status_id=obj.object_status_id,
                selection='auto' if self.automatic else 'manual',
            )
        elif not self.imei:
            data['selection'] = 'no_imei'
        elif not self.options:
            data['selection'] = 'no_match'
        else:
            data['selection'] = 'unknown'
        return data


def ticket_object(diagnostic, imei, *, active):
    """Для новой диагностики заявка может относиться только к выбранному ТС."""
    snapshot = diagnostic.vehicle_snapshot
    if snapshot is None:
        objects = CaObjects.objects.filter(imei=imei)
    else:
        if not snapshot.get('object_id') or snapshot['imei'] != (imei or '').strip():
            return None
        objects = CaObjects.objects.filter(
            pk=snapshot['object_id'], imei=snapshot.get('object_imei', snapshot['imei']),
            sys_mon_id=snapshot['system_id'], sys_mon_object_id=snapshot['sys_mon_object_id'],
        )
    if active:
        return objects.filter(object_status_id=ACTIVE).first()
    return objects.exclude(object_status_id=ACTIVE).first()
