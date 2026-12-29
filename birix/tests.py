from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import RequestFactory, SimpleTestCase
from django.urls import reverse

from .diagnostic_vehicle import DiagnosticVehicles, imei_candidates, ticket_object
from .models import AuthUser, CaObjects, Devices, DevicesDiagnostics, MonitoringSystem, ObjectStatuses
from .views import print_diagnostic


class PrintDiagnosticTests(SimpleTestCase):
    def test_monitoring_system_row(self):
        request = RequestFactory().get(reverse('print_diagnostic', args=[1]))
        request.user = User(is_staff=True)
        for system, expected in (
            (MonitoringSystem(mon_sys_name='Scout'), 'Scout'),
            (MonitoringSystem(mon_sys_name='Без системы мониторинга'), 'Без системы мониторинга'),
            (None, 'Не указана'),
            (MonitoringSystem(mon_sys_name=None), 'Не указана'),
            (MonitoringSystem(mon_sys_name='  '), 'Не указана'),
        ):
            with self.subTest(expected=expected):
                diagnostic = DevicesDiagnostics(
                    device=Devices(device_serial='123', sys_mon=system),
                    programmer=AuthUser(last_name='Иванов'),
                    brought=0,
                )
                with patch('birix.views.get_object_or_404', return_value=diagnostic):
                    response = print_diagnostic(request, diagnostic_id=1)
                self.assertContains(
                    response,
                    f'<tr><td>Система мониторинга</td><td>{expected}</td><td></td></tr>',
                    count=1, html=True,
                )


class DiagnosticVehiclesTests(SimpleTestCase):
    def setUp(self):
        self.device = Devices(device_imei='0012345', device_serial='123',
                              sys_mon=MonitoringSystem(pk=1, mon_sys_name='Scout'))
        self.active = CaObjects(pk=10, object_name='ГАЗ А111АА', imei='0012345',
                                sys_mon=MonitoringSystem(pk=2, mon_sys_name='Fort'),
                                object_status=ObjectStatuses(pk=3, status='На абонентке'))
        self.paused = CaObjects(pk=11, object_name='УАЗ', imei='0012345', sys_mon=self.device.sys_mon,
                                object_status=ObjectStatuses(pk=5, status='Приостановлен'))

    def candidates(self, *objects):
        with patch.object(CaObjects.objects, 'filter') as query:
            query.return_value.select_related.return_value.only.return_value.order_by.return_value = objects
            vehicles = DiagnosticVehicles(self.device)
            query.assert_called_once_with(imei__in=imei_candidates(self.device.device_imei))
            return vehicles

    def test_single_active_and_repeat_print(self):
        candidates = self.candidates(self.active)
        self.assertTrue(candidates.automatic)
        diagnostic = DevicesDiagnostics(
            device=self.device, programmer=AuthUser(last_name='Иванов'), brought=0,
            vehicle_snapshot=candidates.snapshot(),
        )
        self.assertEqual(diagnostic.vehicle_snapshot['object_id'], self.active.pk)
        self.assertEqual(diagnostic.vehicle_snapshot['device_system'], 'Scout')
        self.active.object_name = 'Переименован'
        self.active.sys_mon.mon_sys_name = 'Другая система'
        self.device.device_imei = None
        request = RequestFactory().get(reverse('print_diagnostic', args=[1]))
        request.user = User(is_staff=True)
        with patch('birix.views.get_object_or_404', return_value=diagnostic):
            response = print_diagnostic(request, diagnostic_id=1)
        self.assertContains(response, 'ГАЗ А111АА')
        self.assertContains(
            response, '<tr><td>Система мониторинга</td><td>Fort</td><td></td></tr>',
            count=1, html=True,
        )
        for text in ('Переименован', 'Другая система', 'Scout', 'Система ТС', 'Система терминала'):
            self.assertNotContains(response, text)

    def test_active_and_inactive_both_require_choice(self):
        old_key = next(iter(self.candidates(self.active).options))
        vehicles = self.candidates(self.paused, self.active)
        self.assertEqual(list(vehicles.options.values()), [self.active, self.paused])
        self.assertEqual(vehicles.choices()[0][0], '')
        for key in ('', 'unknown', '999', old_key):
            with self.subTest(key=key), self.assertRaises(ValidationError):
                vehicles.snapshot(key)
        for key, obj in vehicles.options.items():
            snap = vehicles.snapshot(key)
            self.assertEqual(snap['selection'], 'manual')
            self.assertEqual(snap['object_id'], obj.pk)
            self.assertEqual(snap['system_id'], obj.sys_mon_id)
            self.assertEqual(snap['system_name'], vehicles.systems()[key])
            self.assertEqual(DevicesDiagnostics(vehicle_snapshot=snap).monitoring_system,
                             obj.sys_mon.mon_sys_name)

    def test_multiple_active_and_stale_system(self):
        self.paused.object_status = self.active.object_status
        choices = self.candidates(self.active, self.paused)
        self.assertFalse(choices.automatic)
        with self.assertRaises(ValidationError):
            choices.snapshot()
        selected = next(iter(choices.options))
        self.active.sys_mon = self.device.sys_mon
        with self.assertRaises(ValidationError):
            self.candidates(self.active, self.paused).snapshot(selected)

    def test_only_inactive_even_one_requires_manual_choice(self):
        candidates = self.candidates(self.paused)
        with self.assertRaises(ValidationError):
            candidates.snapshot()
        key = next(iter(candidates.options))
        self.assertEqual(candidates.snapshot(key)['selection'], 'manual')
        unknown = candidates.snapshot('unknown')
        self.assertEqual(unknown['selection'], 'unknown')
        self.assertEqual(DevicesDiagnostics(vehicle_snapshot=unknown).monitoring_system, 'Не определена')

    def test_legacy_no_match_and_missing_system_are_distinct(self):
        legacy = DevicesDiagnostics(device=self.device)
        self.assertEqual(legacy.vehicle_name, 'Не зафиксировано')
        self.assertEqual(legacy.monitoring_system, 'Scout')
        missing = self.candidates().snapshot()
        self.assertEqual(missing['selection'], 'no_match')
        self.assertEqual(DevicesDiagnostics(vehicle_snapshot=missing).monitoring_system, 'Не определена')
        self.active.sys_mon = None
        vehicles = self.candidates(self.active)
        self.assertEqual(list(vehicles.systems().values()), ['Не указана'])
        self.assertEqual(DevicesDiagnostics(vehicle_snapshot=vehicles.snapshot()).monitoring_system,
                         'Не указана')
        self.device.device_imei = '  '
        self.assertEqual(DiagnosticVehicles(self.device).snapshot()['selection'], 'no_imei')

    def test_numeric_substrings_preserve_leading_zeros(self):
        codes = imei_candidates('456700123458901')
        self.assertTrue({'456700', '001234', '3458901', '23458901', '456700123458901'} <= codes)
        self.assertFalse({'00123', '123456', '456700999999999', '001-234', ''} & codes)
        self.assertEqual(imei_candidates('00123'), {'00123'})
        self.assertEqual(imei_candidates('x123456'), {'x123456'})

    def test_six_digit_exact_match(self):
        self.active.imei = self.device.device_imei = '001234'
        self.assertEqual(self.candidates(self.active).snapshot()['selection'], 'auto')

    @patch.object(Devices.objects, 'filter')
    def test_six_digit_fragment_requires_confirmation(self, filter_devices):
        self.active.imei = '001234'
        filter_devices.return_value.exclude.return_value.exists.return_value = False
        candidates = self.candidates(self.active)
        self.assertFalse(candidates.automatic)
        with self.assertRaises(ValidationError):
            candidates.snapshot()
        key, label = candidates.choices()[1]
        self.assertIn('Короткий IMEI 001234', label)
        self.assertEqual(candidates.snapshot(key)['selection'], 'manual')
        self.assertEqual(candidates.snapshot('unknown')['selection'], 'unknown')

    @patch.object(Devices.objects, 'filter')
    def test_short_match_and_collision(self, filter_devices):
        self.device.device_imei = '345600123456789'
        other_devices = filter_devices.return_value.exclude.return_value
        other_devices.exists.return_value = False
        candidates = self.candidates(self.active)
        filter_devices.assert_called_once_with(device_imei__contains=self.active.imei)
        key = next(iter(candidates.options))
        self.assertEqual(candidates.snapshot()['object_imei'], self.active.imei)
        other_devices.exists.return_value = True
        conflicted = self.candidates(self.active)
        self.assertFalse(conflicted.automatic)
        for value in ('', key):
            with self.assertRaises(ValidationError):
                conflicted.snapshot(value)
        confirmed = conflicted.snapshot(next(iter(conflicted.options)))
        self.assertEqual(confirmed['selection'], 'manual')

    def test_exact_and_short_active_require_choice(self):
        self.device.device_imei = self.active.imei = '345600123456789'
        short = CaObjects(pk=12, imei='0012345', object_name='КамАЗ', object_status=self.active.object_status)
        candidates = self.candidates(self.active, short)
        with self.assertRaises(ValidationError):
            candidates.snapshot()
        self.assertEqual(len(candidates.options), 2)
        key = candidates.choices()[2][0]
        self.assertEqual(candidates.snapshot(key)['object_id'], 12)
        short.imei = '00123456'
        with self.assertRaises(ValidationError):
            self.candidates(self.active, short).snapshot(key)

    def test_ticket_uses_saved_object_imei_and_supports_old_snapshot(self):
        snap = self.candidates(self.active).snapshot()
        diagnostic = DevicesDiagnostics(vehicle_snapshot=snap)
        for value in ('012345', None):
            if value:
                snap['object_imei'] = value
            else:
                snap.pop('object_imei')
            with patch.object(CaObjects.objects, 'filter') as query:
                ticket_object(diagnostic, self.device.device_imei, active=True)
                self.assertEqual(query.call_args.kwargs['imei'], value or self.device.device_imei)
                self.assertEqual(query.call_args.kwargs['pk'], self.active.pk)
