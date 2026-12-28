from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import RequestFactory, SimpleTestCase
from django.urls import reverse

from .models import AuthUser, Devices, DevicesDiagnostics, MonitoringSystem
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
