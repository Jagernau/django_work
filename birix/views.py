from time import sleep
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.shortcuts import get_object_or_404, render, redirect
from django.views.generic.detail import DetailView
import requests
from birix.utils import get_accouns, get_history
from datetime import datetime, timedelta, date
import birix.models as models
from django.contrib.auth.decorators import login_required
from django.views.generic.edit import UpdateView
from django.views.generic.list import ListView
from django.http import HttpResponse
import pandas as pd
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
import yadisk
import os
from birix.models import CaObjects, Devices, GlobalLogging, DevicesDiagnostics
from birix.forms import UploadFileForm, SmsForm
from birix.sms_sender import MtsSender
from django.urls import reverse


@login_required
@user_passes_test(lambda u: u.is_superuser)
def calendar_call(request):
    if request.method == 'POST':
        start = request.POST['start_date']
        end = request.POST['end_date']
        duration_user = request.POST['duration']
        detes = get_history(start, end)
        officers = get_accouns()
        result = []
        ofice_users = models.AuthUser.objects.all()
        contacts = models.CaContacts.objects.all()
        list_last_names = []
        view_user = request.user.username
        concrete_user = models.AuthUser.objects.filter(username=view_user).first()
        for i in ofice_users:
            list_last_names.append(f"{i.last_name} {i.first_name}")

        for i in detes:
            count = len(str(i).split(","))
            if count >= 8:
                if int(str(i).split(",")[7]) >= int(duration_user):
                    clear_date = str(str(i).split(",")[5]).replace("T", " ").replace("Z", "")
                    clear_type = "Входящий звонок" if str(i).split(",")[1] == "in" else "Исходящий звонок"
                    duration = str(i).split(",")[7]
                    h = int(duration) // 3600
                    m = int(duration) % 3600 // 60
                    s = int(duration) % 60

                    clear_duration = f"{h:02d}:{m:02d}:{s:02d}"
                    clear_name = ""
                    name = str(str(i).split(",")[3]).split("@")[0]
                    contact_name = ""
                    contact_position = ""
                    contact_client = ""
                    for o in officers:
                        if name == o["name"]:
                            clear_name = o["realName"]

                    link_head = str(i).split(",")[8]
                    for phone in contacts:
                        if str(str(i).split(",")[2]) == str(phone.ca_contact_cell_num):
                            contact_name = f"{phone.ca_contact_surname} {phone.ca_contact_name}"
                            contact_position = phone.ca_contact_position
                            contact_client = phone.ca.ca_name
                

                    if clear_name in list_last_names:

                        result.append(
                                {
                                    'date': clear_date,
                                    'type': clear_type,
                                    'number': str(i).split(",")[2],
                                    'name': clear_name,
                                    'duration': clear_duration,
                                    "link": link_head,
                                    "contact_name": contact_name,
                                    "contact_position": contact_position,
                                    "contact_client": contact_client
                                }
                                )
        if request.POST.get('number_phone'):
            number_phone = request.POST.get('number_phone')
            result = [i for i in result if i['number'] == number_phone]

        request.session['result'] = result
        request.session['name_file'] = f"Звонки от {start} по {end}"
        return render(request, 'calendar.html', {'results': result})

    else:
        return render(request, 'calendar.html')


@login_required
@user_passes_test(lambda u: u.is_superuser)
def download_excel(request):
    result = request.session.get('result')
    name_file = request.session.get('name_file')
    df = pd.DataFrame(result)
    df.to_excel(f'{name_file}.xlsx', index=False)
    with open(f'{name_file}.xlsx', 'rb') as f:
        response = HttpResponse(f.read(), content_type='application/vnd.ms-excel')
        response['Content-Disposition'] = f'attachment; filename={name_file}.xlsx'
        return response


@login_required
@user_passes_test(lambda u: u.is_superuser)
def not_present_accounts(request):
    not_present = models.LoginUsers.objects.filter(
       account_status=1,
    ).all()
    results = []
    for i in not_present:
        if not hasattr(i, 'contragent'):
            client = "Нет привязки к клиенту 1с"
        else:
            client = i.contragent.ca_name

        results.append(
                {
                    'login': i.login,
                    'client': client,
                    'id': i.id
                }
                )
    return render(request, 'not_present.html', {'results': results})


@login_required
def home(request):
    " Главная страница сайта "
    return render(request, 'home.html')

class UpdateUserView(LoginRequiredMixin, UpdateView):
    model = models.LoginUsers
    success_message = 'Учётка успешно обновлена'
    fields = ['account_status']
    template_name = 'edit_login.html'
    success_url = '../not_present'

@login_required
def get_contragents_data(request):
    all_contragents = models.Contragents.objects.values("ca_id", "ca_name").distinct()
    all_objects = models.CaObjects.objects.values("id", "contragent", "object_status")
    results = []
    for i in all_contragents:
        abon_count = 0
        test_count = 0
        new_count = 0
        wait_prog = 0
        deact = 0
        for j in all_objects:
            if i["ca_id"] == j["contragent"]:
                if j["object_status"] == 3:
                    abon_count += 1
                if j["object_status"] == 2:
                    test_count += 1
                if j["object_status"] == 1:
                    new_count += 1
                if j["object_status"] == 4:
                    wait_prog += 1
                if j["object_status"] == 7:
                    deact += 1

        results.append(
                {
                    'contragent_name': i["ca_name"],
                    "abon_count": abon_count,
                    "test_count": test_count,
                    "new_count": new_count,
                    "wait_prog": wait_prog,
                    "deact": deact

                }
        )
    sorted_results = sorted(
            results,
            key=lambda a: (a['abon_count'], a['test_count'], a['new_count'], a['wait_prog'], a['deact']), 
            reverse=True
            )
    request.session['result'] = sorted_results
    request.session['name_file'] = f"Контрагенты{datetime.now()}"
                
    return render(request, 'contragents.html', {'results': sorted_results})

class ListLoginsView(LoginRequiredMixin, ListView):
    model = models.LoginUsers
    template_name = 'list_logins.html'
    context_object_name = 'logins'


    
class DetailLoginsView(LoginRequiredMixin, DetailView):
    model = models.LoginUsers
    template_name = 'detail_login.html'
    fields = '__all__'
    def get_logins_object(self):
        objects = models.CaObjects.objects.filter(
            owner_user=self.object.login,
            object_status=3
        ).all()
        return objects
    logins_object = property(get_logins_object)
    context_object_name = 'context'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['logins_object'] = self.logins_object
        return context
        


@login_required
@user_passes_test(lambda u: u.is_superuser)
def objects(request):
    search_name = request.GET.get('search_name')
    search_imei = request.GET.get('search_imei')
    search_client = request.GET.get('search_client')
    objects = models.CaObjects.objects.all()

    if search_name:
        objects = objects.filter(object_name__icontains=search_name)

        objects = objects.order_by('object_name')

        return render(request, 'objects.html', {'objects': objects})

    elif search_imei:
        objects = objects.filter(imei__icontains=search_imei)

        objects = objects.order_by('object_name')

        return render(request, 'objects.html', {'objects': objects})


    if search_client:
        objects = objects.filter(owner_contragent=search_client)

        objects = objects.order_by('object_name')

        return render(request, 'objects.html', {'objects': objects})

    else:
        page = request.GET.get('page', 1)

        paginator = Paginator(objects, 20)
        try:
            objects = paginator.page(page)
        except PageNotAnInteger:
            objects = paginator.page(1)
        except EmptyPage:
            objects = paginator.page(paginator.num_pages)

        return render(request, 'objects.html', {'objects': objects})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def objects_detail(request, pk):
    object = get_object_or_404(models.CaObjects, pk=pk)
    return render(request, 'objects_detail.html', {'object': object})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def get_stock(request):

    all_terminals = models.EquipmentWarehouse.objects.filter(
            terminal_model__isnull=False,
            sensor=None          
            ).values('terminal_model__name')
    all_sensors = models.EquipmentWarehouse.objects.filter(
            terminal_model=None,
            sensor__isnull=False
            ).values('sensor__name')

    all_models_terminals = models.DevicesBrands.objects.all().values('name', "id")
    all_models_sensors = models.SensorBrands.objects.all().values('name', "id")
    terminals_count = {}
    sensors_count = {}

    for terminal in all_models_terminals:
        terminals_count[terminal["name"]] = models.EquipmentWarehouse.objects.filter(terminal_model=terminal["id"]).count()

    for sensor in all_models_sensors:
        sensors_count[sensor["name"]] = models.EquipmentWarehouse.objects.filter(sensor=sensor["id"]).count()


    sorted_terminals = sorted(terminals_count.items(), key=lambda x: x[1], reverse=True)
    sorted_sensors = sorted(sensors_count.items(), key=lambda x: x[1], reverse=True)

    return render(
            request,
            'get_stock.html',
            {
                'all_terminals': all_terminals,
                'all_sensors': all_sensors,
                'group_by_terminals': dict(sorted_terminals),
                'group_by_sensors': dict(sorted_sensors),

            }
            )

def print_view(request, device_id):
    """Печать одной наклейки. Правки на странице остаются в браузере."""
    device = get_object_or_404(
        Devices.objects.select_related('contragent', 'sys_mon'), pk=device_id,
    )
    client = device.contragent
    name = (client.ca_name or '').strip() if client else ''
    short_name = ''
    # Не раскрываем дополнительных данных старых карточек по открытой ссылке.
    if request.user.is_staff:
        name = name or (device.client_name or '').strip()
        short_name = (client.ca_shortname or '').strip() if client else ''

    # Сохраняем прежний формат без служебной пометки в скобках.
    owner = name.partition('(')[0].strip() or name
    short_name = short_name.partition('(')[0].strip() or short_name
    return render(request, 'print_sticker.html', {
        'device_id': str(device.pk),
        'device_owner': owner,
        'short_name': short_name if len(short_name) < len(owner) else '',
        'terminal_date': device.terminal_date,
        'sys_mon': device.sys_mon.mon_sys_name if device.sys_mon else '',
        'itprogrammer': device.itprogrammer_id,
    })


@login_required
def upload_file_view(request, object_id):
    "Загрузка файла тарировки и создание заявок в Okdesk"
    TOKEN = os.getenv('TOKEN_YANDEX') 
    y = yadisk.YaDisk(token=TOKEN) 
    ok_token = os.getenv('OK_TOKEN') 
    ok_url = os.getenv('OK_URL')   
    ca_object = CaObjects.objects.get(id=object_id)
    
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            #Подготовка переменных
            ca_object_contr_id = ca_object.contragent.ok_desk_id #ID контрагента в okdesk
            ca_object_id = ca_object.ok_desk_id #ID объекта в okdesk
            uploaded_file = request.FILES['file'] #Загружаемый файл тарировки
            selected_date = form.cleaned_data['date'] #Дата тарировки
            formatted_date = selected_date.strftime('%d.%m.%Y') #Читабельный формат даты
            owner_name = str(ca_object.contragent).replace('/', '!') #Имя контрагента
            file_name = f"{ca_object.object_name}_{formatted_date}.jpg".replace('/', '!') #Имя файла
            service_man = ca_object.contragent.service_manager #Менеджер закрепленный за контрагентом
            ya_link = f"https://disk.yandex.ru/client/disk/Автотарировки/{owner_name}?idApp=client&dialog=slider&idDialog=%2Fdisk%2FАвтотарировки%2F{owner_name}%2F{file_name}".replace(" ", "%20") #Ссылка на файл в Я.диске
            # Загрузка файла на Яндекс диск
            upload_result = upload_to_yandex_disk(y, request, uploaded_file, owner_name, file_name)
            all_employ = get_all_employ(ok_url, ok_token)
            employ = []
            respon_employ = []
            #Получение ID в okdesk ответственного за контрагента и ID вводившего тарировку менеджера
            if all_employ:
                employ = [empl["id"] for empl in all_employ if empl["last_name"] in request.user.last_name]
                if service_man:
                    respon_employ = [empl["id"] for empl in all_employ if empl["last_name"] in service_man]
                if service_man == None or service_man == 'NULL':
                    respon_employ = [empl["id"] for empl in all_employ if empl["last_name"] in "Пономарев"]
            if upload_result is True:
                messages.success(request, "Файл успешно отправлен на диск")
                #Создание основной заявки по успешному вводу тарировки
                send_result = create_okdesk_ticket(request, ok_token, ok_url, ca_object, ca_object_contr_id, ca_object_id, ya_link, employ)
                if send_result:
                    #Закрытие основной заявки и создание вложенной, на контроль заявки серв. мен.
                    change_status_issues(request, ok_token, ok_url, send_result["id"])
                    create_child_okdesk_ticket(request, ok_token, ok_url, send_result["id"], ca_object_contr_id, respon_employ, ca_object_id)
                    messages.success(request, "Заявка успешно создана в OkDesk")
                else:
                    messages.error(request, "Ошибка при создании заявки")
            else:
                messages.error(request, upload_result)
        else:
            messages.error(request, "Ошибка валидации формы. Пожалуйста, проверьте введенные данные.")
    else:
        form = UploadFileForm(initial={'object_name': ca_object.object_name})
    return render(request, 'upload.html', {'form': form})

def upload_to_yandex_disk(y, request, uploaded_file, owner_contragent, file_name):
    "MKDIR в папку контрагента и отправка файла (y - Token, uploaded_file - загружаемый файл, owner_contragent - хозяин объекта как в 1С, file_name - имя объекта)"

    if not y.check_token():
        return "Токен недействителен."
    folder_path = f"/Автотарировки/{owner_contragent}"
    try:
        if not y.is_dir(folder_path):
            y.mkdir(folder_path)  # Create folder if it doesn't exist
            messages.success(request, f'Папка "{folder_path}" создана.')
        else:
            messages.info(request, f'Папка "{folder_path}" уже существует.')

        yandex_disk_path = f"{folder_path}/{file_name}"

        # Upload the file to Yandex Disk
        with uploaded_file.open('rb') as f:
            y.upload(f, yandex_disk_path)

    except Exception as e:
        return f"Ошибка: {e}"
    return True

def create_okdesk_ticket(request, ok_token, ok_url, object_name, owner, object_id, ya_link, employ):
    "отправка post запроса на создание заявки (ok_token - Токен okdesk, ok_url - Ссылка на okdesk, object_name - имяобъекта, owner - ID контрагента в okdesk, object_id - ID объекта в okdesk, ya_link - Ссылка на файл тарировки в Яндекс, employ - ID вводившего тарировку)"

    url=f"{ok_url}v1/issues/?api_token={ok_token}"

    data = {
            "title": f"Новая тарировка - {object_name}",
            "description": f"Новая тарировка объекта. Ссылка: {ya_link}",
            "company_id": owner,
            "assignee_id": str(employ[0]),
            "maintenance_entity_id": object_id,
            "type": "vvod_tarir",
            "custom_parameters":{"ts_quantity":"1","labor_intensity":"2"}
            }
    try:
        response = requests.post(url, json = data)
        if response.status_code == 200:
            return response.json()
        else:
            messages.error(request, f"Ошибка при создании заявки: {response.text}")
    except Exception as e:
            messages.error(request, f"Ошибка при работе с OkDesk API: {e} --- {data}")

def change_status_issues(request, ok_token, ok_url, ok_issues_id):
    "Закрытие основной заявки в Okdesk (ok_token - Токен okdesk, ok_url - Ссылка на okdesk, ok_issues_id - id основной заявки на ввод тарировки)"
    url = f"{ok_url}/v1/issues/{ok_issues_id}/statuses?api_token={ok_token}"
    data = {
            "code":"tar_complete",
            "comment":"Заявка создана автоматически с помощью робота",
            }
    
    response = requests.post(url, json=data)
    if response.status_code == 200:
        return response.json()
    else:
        messages.error(request, f"Не сохранились данные {response.status_code} {response.text} {data}")

def create_child_okdesk_ticket(request, ok_token, ok_url, ok_issues_id, owner, employ, object_id):
    "Создание вложенной заявки на контроль работы датчика в Okdesk (ok_token - Токен okdesk, ok_url - Ссылка на okdesk, ok_issues_id - ID основной заявки на ввод тарировки, owner - ID контрагента в okdesk, employ - ID специалиста ответственного за контрагента, object_id - ID объекта в okdesk)"
    url=f"{ok_url}v1/issues/?api_token={ok_token}"
    data = {
            "title": f"Контроль работы доп. оборудования",
            "description": f"Проконтролировать работу установленного ДУТа.",
            "company_id": owner,
            "deadline_at": str(date.today() + timedelta(days=14)) + " 17:30",
            "assignee_id": str(employ[0]),
            "maintenance_entity_id": object_id,
            "type": "vn_control_dop_obor",
            "custom_parameters":{"ts_quantity":"1","labor_intensity":"2"},
            "parent_id": ok_issues_id,
            }
    
    response = requests.post(url, json=data)
    if response.status_code == 200:
        return response.json()
    else:
        messages.error(request, f"Не сохранились данные {response.status_code} {response.text} {data}")


def __get_request(url):
        """Универсальный метод для выполнения GET-запросов"""
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
        else:
            response = requests.get(url)
            if response.status_code == 200:
                return response.json()
            else:
                return None

def get_all_employ(ok_url, ok_token):
    return __get_request(f"{ok_url}v1/employees/list?api_token={ok_token}")



from django.utils import timezone

def send_sms(request):
    results = []
    if request.method == 'POST':
        form = SmsForm(request.POST)
        if form.is_valid():
            phone_numbers = form.cleaned_data['phone_numbers']
            message = form.cleaned_data['message']
            for number in phone_numbers:
                sleep(2)
                sender = MtsSender()
                success, detail = sender.send_message(number, message)
                results.append({
                    'number': number,
                    'success': success,
                    'detail': detail
                })
                
                # Логирование действия
                GlobalLogging.objects.create(
                    section_type='SMS',
                    edit_id=request.user.id if request.user.is_authenticated else 0,
                    field='phone_number',
                    old_value=number,
                    new_value=message[:255],  # Обрезаем сообщение до 255 символов
                    change_time=timezone.now(),
                    sys_id=GlobalLogging.SysChoices.null,
                    action=GlobalLogging.ActionChoices.create
                )
    else:
        form = SmsForm()
    
    return render(request, 'send_sms.html', {
        'form': form,
        'results': results
    })


import urllib.parse
import re

@login_required
def check_yandex_files(request, object_id):
    """Проверка существования файлов на Яндекс.Диске"""
    TOKEN = os.getenv('TOKEN_YANDEX')
    y = yadisk.YaDisk(token=TOKEN)
    try:
        ca_object = get_object_or_404(CaObjects, id=object_id)
        owner_contragent = str(ca_object.contragent).replace('/', '!')
        folder_path = f"/Автотарировки/{owner_contragent}"
        
        files = []
        if y.is_dir(folder_path):
            for item in y.listdir(folder_path):
                if item.name.startswith(ca_object.object_name.replace('/', '!')):
                    # Правильное формирование ссылки
                    encoded_folder = urllib.parse.quote(f"Автотарировки/{owner_contragent}")
                    encoded_file = urllib.parse.quote(item.name)
                    
                    web_link = (
                        f"https://disk.yandex.ru/client/disk/{encoded_folder}"
                        f"?idApp=client&dialog=slider"
                        f"&idDialog=%2Fdisk%2F{encoded_folder}%2F{encoded_file}"
                    )
                    
                    files.append({
                        'name': item.name,
                        'url': web_link,
                        'size': item.size,
                        'modified': item.modified
                    })

        
        if not files:
            messages.info(request, "Файлы не найдены на Яндекс.Диске")
            return redirect('admin:birix_caobjects_changelist')
        
        return render(request, 'yandex_files.html', {
            'files': files,
            'object': ca_object
        })
            
    except Exception as e:
        messages.error(request, f"Ошибка: {str(e)}")
        return redirect('admin:birix_caobjects_changelist')

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import DevicesDiagnostics

@login_required
def print_diagnostic(request, diagnostic_id):
    """View для отображения печатной версии диагностики"""
    diagnostics = DevicesDiagnostics.objects.select_related(
        'device__sys_mon', 'device__devices_brand', 'device__contragent', 'programmer',
    )
    obj = get_object_or_404(diagnostics, id=diagnostic_id)
    
    # Проверка прав доступа
    if not request.user.is_staff:
        return render(request, '403.html', status=403)
    
    # Подготовка данных для таблицы
    system_name = obj.monitoring_system
    diagnostic_data = []
    
    # Основная информация
    diagnostic_data.append(('Основная информация', '', ''))
    diagnostic_data.append(('Терминал', str(obj.device), ''))
    diagnostic_data.append(('Серийный номер', obj.device.device_serial if obj.device else '-', ''))
    imei = obj.vehicle_snapshot['imei'] if obj.vehicle_snapshot is not None else obj.device.device_imei
    diagnostic_data.append(('IMEI', imei or '-', ''))
    diagnostic_data.append(('Система мониторинга', system_name, ''))
    diagnostic_data.append(('ТС (объект в СМ)', obj.vehicle_name, ''))
    diagnostic_data.append(('Клиент', obj.device.contragent.ca_name if obj.device and obj.device.contragent else '-', ''))
    diagnostic_data.append(('Программист', str(obj.programmer.last_name), ''))
    diagnostic_data.append(('Принесён', obj.get_brought_display(), ''))
    diagnostic_data.append(('Заключение', obj.comment or '-', ''))
    
    # Даты
    diagnostic_data.append(('', '', ''))
    diagnostic_data.append(('Даты', '', ''))
    diagnostic_data.append(('Дата приёма', obj.accept_date.strftime('%d.%m.%Y %H:%M') if obj.accept_date else '-', ''))
    diagnostic_data.append(('Дата передачи', obj.transfer_date.strftime('%d.%m.%Y %H:%M') if obj.transfer_date else '-', ''))
    
    # Диагностика
    diagnostic_data.append(('', '', ''))
    diagnostic_data.append(('Диагностика', '', ''))
    
    check_fields = [
        ('USB_check', 'USB_comment', 'Подключение по USB'),
        ('PWR_check', 'PWR_comment', 'Основное питание'),
        ('PWR_AKB_check', 'PWR_AKB_comment', 'Резервное питание'),
        ('FIRMWARE_check', 'FIRMWARE_comment', 'Прошивка'),
        ('SATS_check', 'SATS_comment', 'Наличие спутников'),
        ('GSM_check', 'GSM_comment', 'Наличие GSM сигнала'),
        ('ONLINE_check', 'ONLINE_comment', 'Терминал онлайн'),
        ('P485_check', 'P485_comment', 'Порт 485'),
        ('DIGIT_PORT_check', 'DIGIT_PORT_comment', 'Цифровые входы'),
        ('ANALOG_PORT_check', 'ANALOG_PORT_comment', 'Аналоговые входы'),
    ]
    
    for check_field, comment_field, label in check_fields:
        check_value = '✓' if getattr(obj, check_field) else '✗'
        comment_value = getattr(obj, comment_field) or '-'
        diagnostic_data.append((label, comment_value, check_value))
    
    # Комплектация
    diagnostic_data.append(('', '', ''))
    diagnostic_data.append(('Комплектация', '', ''))
    diagnostic_data.append(('GSM антенна', '✓' if obj.GSM_antenna_check else '✗', ''))
    diagnostic_data.append(('GPS антенна', '✓' if obj.GPS_antenna_check else '✗', ''))
    diagnostic_data.append(('Разъем питания', '✓' if obj.CABEL_check else '✗', ''))
    diagnostic_data.append(('SIM-карта', obj.SIM_comment or '-', '✓' if obj.SIM_check else '✗'))
    
    # Передача
    diagnostic_data.append(('', '', ''))
    diagnostic_data.append(('Передача устройства', '', ''))
    diagnostic_data.append(('Куда отдан', obj.get_whom_tranfer_display() if obj.whom_tranfer else '-', ''))
    
    context = {
        'title': f'Акт диагностики терминала {obj.device.device_serial if obj.device else "N/A"}',
        'object': obj,
        'system_name': system_name,
        'diagnostic_data': diagnostic_data,
    }
    
    return render(request, 'devices_diagnostics_print.html', context)
