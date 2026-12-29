from unittest.mock import patch

from django.contrib import admin
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.test import RequestFactory, SimpleTestCase, override_settings
from django.urls import reverse

from .models import CaObjects, MonitoringSystem
from .object_duplicates import ObjectDuplicates, plates


class ObjectDuplicatesTests(SimpleTestCase):
    def groups(self, *names):
        return ObjectDuplicates(enumerate(names, 1)).groups

    def test_normalize_plate_and_keep_leading_zeros(self):
        group, = self.groups('ГАЗ а 012 вC-152', 'A012BC152_2216', 'А120ВС152')
        self.assertEqual(group.plate, 'А012ВС152')
        self.assertEqual(group.ids, {1, 2})
        self.assertFalse(group.missing_region)

    def test_different_explicit_regions(self):
        for name in ('Т901АК52', 'Т901АК/52', 'Т901АК(52)', 'Т901АК 52RUS',
                     'КамАЗТ901АК 52', 'Т901АК52 Т901АК'):
            with self.subTest(name=name):
                self.assertFalse(self.groups('Т901АК152', name))

    def test_missing_region_does_not_merge_conflicting_full_plates(self):
        groups = self.groups('Т901АК152', 'Т901АК52', 'Т901АК_2216')
        self.assertEqual({g.plate: g.ids for g in groups},
                         {'Т901АК152': {1, 3}, 'Т901АК52': {2, 3}})
        self.assertTrue(all(g.missing_region for g in groups))

    def test_same_name_and_plate_count_once(self):
        group, = self.groups('Ford Focus с533но', 'FORD_focus  С533НО')
        self.assertEqual(group.reason, 'Госномер и название')
        self.assertTrue(group.missing_region)

    def test_match_whole_names_and_ignore_empty_values(self):
        group, = self.groups(' ТГМ 23 ', 'тгм-23', 'ТГМ 230', '', ' ', None, None, '-', '-')
        self.assertEqual(group.ids, {1, 2})
        self.assertEqual(group.reason, 'Название')

    def test_multiple_plates_and_special_equipment(self):
        self.assertEqual(list(plates('КамАЗА123ВС52/ТЕ5731 54')),
                         [('А123ВС', '52'), ('ТЕ5731', '54')])
        group, = self.groups('парк_5323АА52', 'трактор 5323 АА')
        self.assertEqual(group.plate, '5323АА52')
        self.assertFalse(self.groups('Т901АК Т901АК'))


class ObjectDuplicatesAdminTests(SimpleTestCase):
    def setUp(self):
        self.model_admin = admin.site._registry[CaObjects]
        self.url = reverse('admin:birix_caobjects_duplicates')
        self.request = RequestFactory().get(self.url)
        self.request.user = User(is_active=True, is_staff=True, is_superuser=True)

    def test_object_permissions_before_queries(self):
        self.request.user.is_superuser = False
        self.request.user._perm_cache = set()
        with self.assertRaises(PermissionDenied):
            self.model_admin.duplicates_view(self.request)

    def test_only_active_objects_and_one_lookup_per_request(self):
        with patch.object(self.model_admin, 'get_queryset') as queryset:
            active = queryset.return_value.filter.return_value
            active.order_by.return_value.values_list.return_value.iterator.return_value = [
                (1, 'а123вс52'), (2, 'КАМАЗ А123ВС52'), (3, 'УАЗ'),
            ]
            self.assertEqual(self.model_admin.get_duplicates(self.request).ids, {1, 2})
            self.model_admin.get_duplicates(self.request)
            queryset.assert_called_once_with(self.request)
            queryset.return_value.filter.assert_called_once_with(object_status_id=3)
            self.model_admin.get_duplicates(RequestFactory().get(self.url))
            self.assertEqual(queryset.call_count, 2)

    @override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
    def test_filter_keeps_other_system_and_card_links(self):
        self.request.GET = self.request.GET.copy()
        self.request.GET.update({'scope': 'cross', 'system': '1', 'q': 'КАМАЗ'})
        vehicles = [
            CaObjects(pk=10, object_name='КАМАЗ А123ВС52',
                      sys_mon=MonitoringSystem(pk=1, mon_sys_name='СМ 1')),
            CaObjects(pk=20, object_name='А123ВС52',
                      sys_mon=MonitoringSystem(pk=2, mon_sys_name='СМ 2')),
        ]
        duplicates = ObjectDuplicates((obj.pk, obj.object_name) for obj in vehicles)
        with patch.object(self.model_admin, 'get_duplicates', return_value=duplicates), \
                patch.object(self.model_admin, 'get_queryset') as queryset:
            filtered = queryset.return_value.filter.return_value
            filtered.select_related.return_value.only.return_value = vehicles
            response = self.model_admin.duplicates_view(self.request).render()
        self.assertEqual(response.context_data['object_count'], 2)
        for obj in vehicles:
            self.assertContains(response, reverse('admin:birix_caobjects_change', args=[obj.pk]))

    def test_label_escapes_name_and_keeps_excel_field(self):
        obj = CaObjects(pk=1, object_name='<Тест>')
        obj.duplicate_url = self.url + '?object=1'
        self.assertIn('&lt;Тест&gt;', self.model_admin.duplicate_name(obj))
        self.assertIn('duplicate_name', self.model_admin.get_list_display(self.request))
        self.assertIn('object_name', self.model_admin.list_display)
