"""Подсветка в списке объектов и отдельная страница сверки в админке."""
from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html

from .object_duplicates import PLATE_LETTERS, ObjectDuplicates, normalize

ACTIVE = 3


class DuplicateFilter(admin.SimpleListFilter):
    title = 'Дубли на абонентке'
    parameter_name = 'duplicates'

    def lookups(self, request, model_admin):
        self.ids = model_admin.get_duplicates(request).ids
        return (('yes', 'Только дубли'), ('no', 'Без дублей'))

    def queryset(self, request, queryset):
        if self.value() == 'yes':
            return queryset.filter(pk__in=self.ids)
        if self.value() == 'no':
            return queryset.exclude(pk__in=self.ids)
        return queryset


def matches_search(query, group, objects):
    plate_query = query.translate(PLATE_LETTERS).replace(' ', '').replace('/', '')
    if not query or query in group.name or (plate_query and plate_query in group.plate):
        return True
    for obj in objects:
        fields = (obj.object_name, obj.imei, obj.sys_mon_object_id, str(obj.pk),
                  obj.contragent and obj.contragent.ca_name, obj.owner_contragent,
                  obj.sys_mon and obj.sys_mon.mon_sys_name)
        if any(query in normalize(value) for value in fields):
            return True
    return False


class DuplicateAdminMixin:
    def get_duplicates(self, request):
        # Ищем во всей доступной выборке до фильтров, поиска и разбивки на страницы.
        # ModelAdmin общий для пользователей, поэтому результат живет только в request.
        if not hasattr(request, '_ca_duplicates'):
            rows = (self.get_queryset(request).filter(object_status_id=ACTIVE)
                    .order_by().values_list('pk', 'object_name').iterator())
            request._ca_duplicates = ObjectDuplicates(rows)
        return request._ca_duplicates

    def get_list_display(self, request):
        # Оставляем исходный list_display для действия download_excel.
        return tuple('duplicate_name' if field == 'object_name' else field
                     for field in super().get_list_display(request))

    def get_changelist_instance(self, request):
        cl = super().get_changelist_instance(request)
        duplicates = self.get_duplicates(request)
        cl.duplicate_count = len(duplicates.ids)
        url = reverse('admin:birix_caobjects_duplicates')
        for obj in cl.result_list:
            if obj.pk in duplicates.ids:
                obj.duplicate_url = f'{url}?object={obj.pk}'
        return cl

    @admin.display(description='Название объекта', ordering='object_name')
    def duplicate_name(self, obj):
        if not getattr(obj, 'duplicate_url', None):
            return obj.object_name
        return format_html(
            '<a class="object-duplicate" href="{}" title="Сравнить объекты">'
            '{} <span>Возможный дубль</span></a>', obj.duplicate_url, obj.object_name,
        )

    def get_urls(self):
        return [
            path('duplicates/', self.admin_site.admin_view(self.duplicates_view),
                 name='birix_caobjects_duplicates'),
        ] + super().get_urls()

    def duplicates_view(self, request):
        if not self.has_view_or_change_permission(request):
            raise PermissionDenied
        duplicates = self.get_duplicates(request)
        objects = (self.get_queryset(request)
                   .filter(pk__in=duplicates.ids, object_status_id=ACTIVE)
                   .select_related('sys_mon', 'contragent')
                   .only('object_name', 'imei', 'sys_mon_object_id', 'owner_contragent',
                         'sys_mon__mon_sys_name', 'contragent__ca_name'))
        by_pk = {obj.pk: obj for obj in objects}
        systems = {str(obj.sys_mon_id): obj.sys_mon.mon_sys_name for obj in by_pk.values()
                   if obj.sys_mon}
        params = request.GET
        query = normalize(params.get('q'))
        groups = []
        visible_ids = set()
        for group in duplicates.groups:
            members = [by_pk[pk] for pk in sorted(group.ids) if pk in by_pk]
            if len(members) < 2:
                continue
            system_ids = {obj.sys_mon_id for obj in members}
            cross = len(system_ids - {None}) > 1
            if params.get('scope') == 'cross' and not cross:
                continue
            if params.get('scope') == 'same' and (cross or None in system_ids):
                continue
            if params.get('kind') == 'plate' and not group.plate:
                continue
            if params.get('kind') == 'name' and not group.name:
                continue
            if params.get('kind') == 'region' and not group.missing_region:
                continue
            # При выборе одного объекта, клиента или СМ сохраняем всю группу.
            if params.get('object') and not any(str(o.pk) == params['object'] for o in members):
                continue
            if params.get('system') and not any(str(o.sys_mon_id) == params['system'] for o in members):
                continue
            if not matches_search(query, group, members):
                continue
            visible_ids.update(o.pk for o in members)
            groups.append({'match': group, 'members': members, 'cross': cross,
                           'unknown_system': None in system_ids})

        groups.sort(key=lambda g: (not g['cross'], g['match'].plate or g['match'].name))
        page = Paginator(groups, 20).get_page(params.get('page'))
        filters = params.copy()
        filters.pop('page', None)
        request.current_app = self.admin_site.name
        return TemplateResponse(request, 'admin/birix/caobjects/duplicates.html', {
            **self.admin_site.each_context(request),
            'title': 'Возможные дубли на абонентке',
            'opts': self.model._meta,
            'page': page,
            'query_string': filters.urlencode(),
            'systems': sorted(systems.items(), key=lambda item: item[1] or ''),
            'object_count': len(visible_ids),
            'cross_count': sum(g['cross'] for g in groups),
        })
