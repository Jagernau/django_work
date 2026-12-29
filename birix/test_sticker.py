from datetime import datetime, timezone
from unittest.mock import patch

from django.contrib.auth.models import AnonymousUser, User
from django.test import RequestFactory, SimpleTestCase
from django.urls import reverse

from .models import Contragents, Devices, MonitoringSystem
from .views import print_view


class StickerTests(SimpleTestCase):
    def sticker(self, device, user=None, **params):
        url = reverse('print', args=[device.pk])
        self.assertEqual(url, f'/print_sticker/{device.pk}/')
        request = RequestFactory().get(url, params)
        request.user = user if user is not None else User(is_staff=True)
        with patch('birix.views.get_object_or_404', return_value=device), \
                patch.object(Devices, 'save') as save:
            response = print_view(request, device.pk)
        save.assert_not_called()
        return response

    def test_existing_fields_and_short_name(self):
        device = Devices(
            pk=42, itprogrammer_id=27, terminal_date=datetime(2026, 12, 21, tzinfo=timezone.utc),
            contragent=Contragents(ca_name='Автопарк ООО (ЭДО)', ca_shortname='Автопарк'),
            sys_mon=MonitoringSystem(mon_sys_name='СМ (Филиал)'),
        )
        response = self.sticker(device, client='Замена', note='Комментарий')
        for expected in ('Автопарк ООО</textarea>', 'data-name="Автопарк"', '21.12.2026',
                         'СМ (Филиал)', 'id="programmer">27', 'size: 32mm 22mm'):
            self.assertContains(response, expected)
        for unexpected in ('(ЭДО)', 'Замена', 'Комментарий'):
            self.assertNotContains(response, unexpected)

    def test_legacy_client_and_missing_relations(self):
        device = Devices(pk=17, client_name='Клиент из терминала')
        response = self.sticker(device)
        self.assertContains(response, 'Клиент из терминала</textarea>')
        self.assertNotContains(response, 'None')
        self.assertNotContains(response, 'id="short"')
        self.assertNotContains(self.sticker(device, AnonymousUser()), 'Клиент из терминала')

    def test_blank_label_opens_for_manual_entry(self):
        response = self.sticker(Devices(pk=3))
        self.assertContains(response, 'id="client"')
        self.assertContains(response, 'id="note"')
        self.assertNotContains(response, 'None')

    def test_client_text_is_escaped(self):
        device = Devices(pk=18, contragent=Contragents(
            ca_name='Автопарк </textarea><script>1</script>', ca_shortname='А"Б',
        ))
        response = self.sticker(device)
        self.assertContains(response, '&lt;/textarea&gt;&lt;script&gt;')
        self.assertContains(response, 'data-name="А&quot;Б"')
        self.assertNotContains(response, '<script>1</script>')
