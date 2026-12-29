# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models
from django.core.exceptions import ValidationError
from birix.validators import validate_login, validate_password, validate_sim_tel_number, validate_sim_iccid_number


class CellOperator(models.Model):
    name = models.CharField(max_length=60, db_comment='Имя сотового оператора')
    ca_price = models.IntegerField(blank=True, null=True, db_comment='цена для клиентов')
    sun_price = models.IntegerField(blank=True, null=True, db_comment='Цена для Сантел')

    class Meta:
        managed = False
        db_table = 'Cell_operator'
        verbose_name = 'Сотовый оператор'
        verbose_name_plural = 'Сотовые операторы'

    def __str__(self):
        return self.name

class Contragents(models.Model):
    ca_id = models.AutoField(primary_key=True)
    ca_holding = models.ForeignKey(
            'Holdings', 
            models.DO_NOTHING, 
            blank=True, null=True, 
            db_comment='ID холдинга',
            verbose_name='Холдинг',
            )
    ca_name = models.CharField(
            max_length=255, 
            blank=True,
            null=True, 
            db_comment='Название контрагента',
            verbose_name='Название',
            )
    ca_shortname = models.CharField(
            max_length=250, 
            blank=True, 
            null=True,
            verbose_name='Короткое название',
            )
    ca_inn = models.CharField(
            max_length=60,
            blank=True,
            null=True, 
            db_comment='ИНН контрагента',
            verbose_name='ИНН',
            )
    ca_kpp = models.CharField(
            max_length=60,
            blank=True,
            null=True,
            db_comment='КПП контрагента',
            verbose_name='КПП',
            )
    ca_bill_account_num = models.CharField(
            max_length=60, 
            blank=True,
            null=True, 
            db_comment='Расчетный счет',
            verbose_name='Расчетный счет',
            )
    ca_bill_account_bank_name = models.CharField(
            max_length=60,
            blank=True, 
            null=True,
            db_comment='Наименование банка',
            verbose_name='Наименование банка',
            )
    ca_bill_account_ogrn = models.CharField(
            max_length=60, 
            blank=True,
            null=True,
            db_comment='ОГРН',
            verbose_name='ОГРН',
            )
    ca_edo_connect = models.IntegerField(
            blank=True, 
            null=True,
            db_comment='Обмен ЭДО',
            verbose_name='Обмен ЭДО',
            )
    ca_field_of_activity = models.CharField(
            max_length=260,
            blank=True,
            null=True, 
            db_comment='Сфера деятельности',
            verbose_name='Сфера деятельности',
            )
    ca_type = models.CharField(
            max_length=60, 
            blank=True, 
            null=True, 
            db_comment='тип компании',
            verbose_name='Тип',
            )
    unique_onec_id = models.CharField(
            max_length=100, 
            blank=True, 
            null=True,
            db_comment='уникальный id в 1С контрагента ',
            verbose_name='Уникальный id в 1С',
            )
    registration_date = models.DateField(
            blank=True,
            null=True, 
            db_comment='Дата регистрации в 1С',
            verbose_name='Дата регистрации',
            )
    key_manager = models.CharField(
            max_length=200, 
            blank=True,
            null=True, 
            db_comment='Основной менеджер ',
            verbose_name='Основной менеджер',
            )
    actual_address = models.CharField(
            max_length=300, 
            blank=True,
            null=True, 
            db_comment='Фактический адрес ',
            verbose_name='Фактический адрес',
            )
    registered_office = models.CharField(
            max_length=300, 
            blank=True, 
            null=True, 
            db_comment='Юридический адрес ',
            verbose_name='Юридический адрес',
            )
    phone = models.CharField(
            max_length=200,
            blank=True, 
            null=True,
            db_comment='Телефон ',
            verbose_name='Телефон',
            )
    ok_desk_id = models.IntegerField(
            blank=True,
            null=True,
            db_comment='id в ОК деске',
            verbose_name='ID контрагента в Okdesk',
            )

    service_manager = models.CharField(max_length=100, blank=True, null=True, db_comment='Имя прикреплённого менеджера тех поддержки')

    class Meta:
        managed = False
        db_table = 'Contragents'
        verbose_name = 'Контрагент'
        verbose_name_plural = 'Контрагенты'

    def __str__(self):
        return self.ca_name

class LoginUsers(models.Model):
    class StatusChoices(models.IntegerChoices):
        if_active = 1, 'Не подверждена но активирована'
        inactive = 0, "Заблокирована"
        verified = 2, 'Подверждена и активирована'
        testing = 3, "Тестовая"
        fake = 4, "Фейковая. Для учёта ТС"
    class BillingChoices(models.IntegerChoices):
        not_in_billing = 0, 'Не биллинговая'
        in_billing = 1, 'Биллинговая учётка'

    class AktivChoices(models.IntegerChoices):
        not_act = 0, 'Не активна'
        act = 1, 'Активна'

    client_name = models.CharField(
            max_length=200, 
            blank=True,
            null=True,
            verbose_name='Название клиента',
            )
    login = models.CharField(
            max_length=60,
            blank=True, 
            null=False,
            verbose_name='Логин',
            )
    email = models.CharField(
            max_length=60, 
            blank=True, 
            null=True,
            )
    password = models.CharField(
            max_length=60,
            blank=True, 
            null=False,
            verbose_name='Пароль',
            )
    date_create = models.DateField(
            blank=True,
            null=False,
            verbose_name='Дата создания',
            )
    system = models.ForeignKey(
            'MonitoringSystem',
            models.DO_NOTHING, 
            blank=True,
            null=False,
            verbose_name='Система мониторинга',
            )
    contragent = models.ForeignKey(
            Contragents, 
            models.DO_NOTHING, 
            blank=True, 
            null=False, 
            db_comment='ID контрагента',
            verbose_name='Контрагент как в 1С',
            )
    comment_field = models.CharField(
            max_length=270, 
            blank=True, 
            null=True,
            db_comment='Поле с комментариями',
            verbose_name='Комментарии',
            )
    ca_uid = models.CharField(
            max_length=100,
            blank=True,
            null=True, 
            db_comment='Уникальный id контрагента',
            verbose_name='Уникальный id контрагента',
            )
    account_status = models.SmallIntegerField(
            blank=True,
            null=False,
            db_comment='Статус аккаунта',
            verbose_name='Статус аккаунта',
            choices=StatusChoices.choices,
            )
    is_billing = models.SmallIntegerField(
            blank=True,
            null=True,
            db_comment='На билинге',
            verbose_name='Признак биллинговости',
            choices=BillingChoices.choices,
            default=BillingChoices.in_billing
            )
    onec_contracts_id = models.IntegerField(blank=True, null=True, db_comment='ID договора', verbose_name='ID договора')
    id_login_in_sys = models.CharField(max_length=200, blank=True, null=True, db_comment='Ид пользователя в системе', verbose_name='ID пользователя в СМ')
    last_entry = models.DateTimeField(blank=True, null=True, db_comment='Дата последнего входа\r\nПользователя', verbose_name='Последний вход')
    login_enabling = models.IntegerField(blank=True, null=True, db_comment='0-не активен\r\n1-активен', verbose_name='Активность', choices=AktivChoices.choices)


    def clean(self):
        super().clean()
        login_str = str(self.login)
        password_str = str(self.password)
        if self.pk is None:
            validate_login(login_str)
            validate_password(password_str)


    class Meta:
        managed = False
        db_table = 'Login_users'
        verbose_name = 'Логин пользователя'
        verbose_name_plural = '2__Логины пользователей'


    def __str__(self):
        return self.login


class AdditionalStatuses(models.Model):
    id_status = models.AutoField(primary_key=True)
    add_status_name = models.CharField(max_length=200, db_comment='Имя дополнителя приостановленной причины')
    status_code = models.IntegerField(db_comment='Код статуса')
    detail = models.CharField(max_length=300, db_comment='Детальное описание')

    class Meta:
        managed = False
        db_table = 'additional_statuses'
        unique_together = (('add_status_name', 'status_code'),)
        db_table_comment = 'Таблица дополнительных статусов'

    def __str__(self):
        return self.add_status_name

class AuthGroup(models.Model):
    name = models.CharField(unique=True, max_length=150)

    class Meta:
        managed = False
        db_table = 'auth_group'
        verbose_name = 'Группа'
        verbose_name_plural = 'Группы'


class AuthGroupPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)
    permission = models.ForeignKey('AuthPermission', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_group_permissions'
        unique_together = (('group', 'permission'),)


class AuthPermission(models.Model):
    name = models.CharField(max_length=255)
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING)
    codename = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'auth_permission'
        unique_together = (('content_type', 'codename'),)


class AuthUser(models.Model):
    password = models.CharField(max_length=128)
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.IntegerField()
    username = models.CharField(unique=True, max_length=150)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.CharField(max_length=254)
    is_staff = models.IntegerField()
    is_active = models.IntegerField()
    date_joined = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'auth_user'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.username

class AuthUserGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_groups'
        unique_together = (('user', 'group'),)


class AuthUserUserPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    permission = models.ForeignKey(AuthPermission, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_user_permissions'
        unique_together = (('user', 'permission'),)


class Billing(models.Model):
    bil_id = models.AutoField(primary_key=True, db_comment='ID билинга')
    sys_mon = models.ForeignKey(
            'MonitoringSystem', 
            models.DO_NOTHING, 
            db_comment='ID системы мониторинга',
            verbose_name='ID системы мониторинга',
            )
    sys_mon_price = models.IntegerField(
            db_comment='Стоимость СМ для КЛ',
            verbose_name='Стоимость СМ для КЛ',
            )
    retrans = models.ForeignKey(
            'ObjectRetranslators', 
            models.DO_NOTHING, blank=True, 
            null=True, 
            db_comment='ID ретрансляции',
            verbose_name='ID ретрансляции',
            )
    retrans_name = models.CharField(
            max_length=50,
            blank=True, 
            null=True, 
            db_comment='Название ретрансляции',
            verbose_name='Название ретрансляции',
            )
    retrans_price = models.IntegerField(
            blank=True, 
            null=True, 
            db_comment='Цена ретрансляции',
            verbose_name='Цена ретрансляции',
            )
    obj = models.ForeignKey(
            'CaObjects',
            models.DO_NOTHING,
            db_comment='ID объекта в БД',
            verbose_name='ID объекта в БД',
            )
    obj_name = models.CharField(
            max_length=100, 
            db_comment='Название объекта',
            verbose_name='Название объекта',
            )
    sim = models.ForeignKey(
            'SimCards', 
            models.DO_NOTHING,
            blank=True, 
            null=True,
            db_comment='ID СИМКАРТЫ',
            verbose_name='ID СИМКАРТЫ',
            )
    sim_operat_name = models.CharField(
            max_length=50, 
            blank=True, 
            null=True,
            db_comment='Имя оператора',
            verbose_name='Имя оператора',
            )
    sim_price = models.IntegerField(
            blank=True,
            null=True,
            db_comment='Цена сим для КЛ',
            verbose_name='Цена сим для КЛ',
            )
    client = models.ForeignKey(
            Contragents, 
            models.DO_NOTHING, 
            blank=True, 
            null=True, 
            db_comment='ID клиента',
            verbose_name='ID клиента',
            )
    client_name = models.CharField(
            max_length=300,
            blank=True,
            null=True, 
            db_comment='Имя клиента',
            verbose_name='Имя клиента',
            )
    client_inn = models.CharField(
            max_length=200, 
            blank=True,
            null=True, 
            db_comment='ИНН Клиента',
            verbose_name='ИНН Клиента',
            )
    discount_client = models.JSONField(
            blank=True, 
            null=True, 
            db_comment="СКИДКИ КЛИЕНТА\r\n[{'dis_id': 1, 'dis_name': 'Лояльность'},\r\n {'dis_id': 2, 'dis_name': 'Кол-во объектов > 50'},\r\n]",
            verbose_name='СКИДКИ КЛИЕНТА',
            )
    discount_client_rate = models.IntegerField(
            blank=True, 
            null=True, 
            db_comment='Итоговый процент Скидки',
            verbose_name='Итоговый процент СКИДКИ КЛИЕНТА',
            )
    obj_status = models.ForeignKey(
            'ObjectStatuses', 
            models.DO_NOTHING, 
            db_comment='ID статуса объекта',
            verbose_name='ID статуса объекта',
            )
    discount_obj = models.JSONField(
            blank=True,
            null=True, 
            db_comment="СКИДКИ ОБЪЕКТА [{'dis_id': 1, 'dis_name': 'Лояльность'}, {'dis_id': 2, 'dis_name': 'Дружественный'}, ]",
            verbose_name='СКИДКИ ОБЪЕКТА',
            )
    discount_obj_rate = models.IntegerField(
            blank=True, 
            null=True, 
            db_comment='Процент скидок на объект',
            verbose_name='Процент скидок на объект',
            )
    record_time = models.DateTimeField(
            db_comment='Время создания записи',
            verbose_name='Время записи',
            )
    obj_status_name = models.CharField(
            max_length=50, 
            db_comment='Имя статуса объекта',
            verbose_name='Имя статуса объекта',
            )
    obj_group_name = models.CharField(
            max_length=400, 
            blank=True, 
            null=True, 
            db_comment='Название группы объектов как в СМ',
            verbose_name='Группа объектов в СМ',
            )
    obj_group_id = models.CharField(
            max_length=400, 
            db_comment='ИД группы объектов',
            verbose_name='ИД группы объектов',
            )
    obj_id_in_sys = models.CharField(
            max_length=300,
            db_comment='ID объекта в системе мониторинга',
            verbose_name='ID объекта в системе',
            )
    sys_mon_name = models.CharField(
            max_length=100, 
            db_comment='Название системы мониторинга',
            verbose_name='Система мониторинга',
            )
    client_login = models.CharField(
            max_length=400, 
            db_comment='Логин клиента',
            verbose_name='Логин клиента',
            )
    client_kpp = models.CharField(
            max_length=200, 
            blank=True, 
            null=True, 
            db_comment='Клиентский КПП',
            verbose_name='Клиентский КПП',
            )
    total_sum = models.IntegerField(
            blank=True, 
            null=True, 
            db_comment='Итоговая сумма',
            verbose_name='Итоговая сумма',
            )
    obj_imei = models.CharField(
            max_length=200, 
            blank=True, 
            null=True, 
            db_comment='ИМЕЙ объекта',
            verbose_name='IMEI объекта',
            )

    class Meta:
        managed = False
        db_table = 'billing'
        db_table_comment = 'Таблица снимок параметров билинга за день'
        verbose_name = '10_Биллинг'
        verbose_name_plural = '10_Биллинги'


class CaContacts(models.Model):
    class PositionChoices(models.TextChoices):
        DIRECTOR = 'Директор', 'Директор'
        MANAGER = 'Менеджер', 'Менеджер'
        ACCOUNTANT = 'Бухгалтер', 'Бухгалтер'
        MONTAGER = 'Монтажник', 'Монтажник'
        IT_TECH = 'IT_специалист', 'IT_специалист'
        DISPETCHER = 'Диспетчер', 'Диспетчер'
        DRIVER = 'Водитель', 'Водитель'
        TECH_SUPPORT = 'Техподдержка', 'Техподдержка'



    ca_contact_id = models.AutoField(primary_key=True)
    ca = models.ForeignKey(
            Contragents,
            models.DO_NOTHING, 
            blank=True,
            null=True,
            db_comment='id компании',
            verbose_name='Компания как в 1С',
            )
    ca_contact_name = models.CharField(
            max_length=255,
            blank=True,
            null=True,
            db_comment='Имя контактного лица',
            verbose_name='Имя контактного лица',
            )
    ca_contact_surname = models.CharField(
            max_length=255, 
            blank=True, 
            null=True, 
            db_comment='Фамилия контактного лица',
            verbose_name='Фамилия контактного лица',
            )
    ca_contact_middlename = models.CharField(
            max_length=255, 
            blank=True, 
            null=True, 
            db_comment='Отчество контактного лица',
            verbose_name='Отчество контактного лица',
            )
    ca_contact_cell_num = models.CharField(
            max_length=255,
            blank=True,
            null=True,
            db_comment='Сотовый телефон контакт. лица',
            unique=True,
            verbose_name='Сотовый телефон контакт. лица',
            )
    ca_contact_work_num = models.CharField(
            max_length=255, 
            blank=True,
            null=True,
            db_comment='Рабочий телефон к.л.',
            verbose_name='Рабочий телефон к.л.',
            )
    ca_contact_email = models.CharField(
            max_length=255,
            blank=True,
            null=True,
            db_comment='Электр.почт. к.л',
            verbose_name='Электр.почт. к.л',
            )
    ca_contact_position = models.CharField(
            max_length=255,
            blank=True, 
            null=True,
            db_comment='Должность к.л.',
            verbose_name='Должность к.л.',
            choices=PositionChoices.choices,
            )

    class Meta:
        managed = False
        db_table = 'ca_contacts'
        verbose_name = 'Контакты'
        verbose_name_plural = 'Контакты'

    def __str__(self):
        return self.ca_contact_name


class CaContracts(models.Model):
    contract_id = models.AutoField(primary_key=True)
    ca = models.ForeignKey(Contragents, models.DO_NOTHING, blank=True, null=True, db_comment='ID контрагента')
    contract_type = models.CharField(max_length=50, blank=True, null=True, db_comment='Тип договора')
    contract_num_prefix = models.CharField(max_length=50, blank=True, null=True, db_comment='Префикс номера договора')
    contract_num = models.CharField(max_length=50, blank=True, null=True, db_comment='Номер договора')
    contract_payment_term = models.CharField(max_length=50, blank=True, null=True, db_comment='условия оплаты')
    contract_payment_period = models.CharField(max_length=50, blank=True, null=True, db_comment='Период оплаты')
    contract_start_date = models.DateField(blank=True, null=True, db_comment='Дата заключения договора')
    contract_expired_date = models.DateField(blank=True, null=True, db_comment='Дата завершения договора')

    class Meta:
        managed = False
        db_table = 'ca_contracts'


class CaObjects(models.Model):
    sys_mon = models.ForeignKey(
            'MonitoringSystem', 
            models.DO_NOTHING, 
            blank=True,
            null=True,
            db_comment='ID системы мониторинга',
            verbose_name='Система мониторинга',
            )
    sys_mon_object_id = models.CharField(max_length=50, blank=True, null=True, db_comment='ID объекта в системе мониторинга')
    object_name = models.CharField(
            max_length=70,
            blank=True,
            null=True,
            db_comment='Название объекта',
            verbose_name='Название объекта',
            )
    object_status = models.ForeignKey(
            'ObjectStatuses',
            models.DO_NOTHING, 
            db_column='object_status',
            blank=True,
            null=True,
            db_comment='Статус объекта ссылается к статусам',
            verbose_name='Статус объекта',
            )
    owner_contragent = models.CharField(
            max_length=200, 
            blank=True, 
            null=True, 
            db_comment='Хозяин контрагент',
            verbose_name='Контрагент в системе мониторинга',
            )
    owner_user = models.CharField(
            max_length=255,
            blank=True, 
            null=True, 
            db_comment='Хозяин юзер',
            verbose_name='Логин юзера в системе мониторинга',
            )
    imei = models.CharField(
            max_length=100, 
            blank=True, 
            null=True, 
            db_comment='идентификатор терминала',
            verbose_name='IMEI терминала',
            )
    parent_id_sys = models.CharField(max_length=200, blank=True, null=True, db_comment='Id клиента в системе мониторинга')
    contragent = models.ForeignKey(
            Contragents, 
            models.DO_NOTHING, 
            blank=True, 
            null=True,
            verbose_name='Контрагент как в 1С',
            )
    ok_desk_id = models.IntegerField(
            blank=True,
            null=True,
            db_comment='ID объекта в ОК-деске',
            verbose_name='ID объекта в Okdesk',
            )
    addition_status_id = models.IntegerField(
            blank=True, 
            null=True, 
            db_comment='ID статуса доп',
            verbose_name='ID причины приостановки',
            )

    class Meta:
        managed = False
        db_table = 'ca_objects'
        verbose_name = 'Объект'
        verbose_name_plural = '1__Объекты'


    def __str__(self):
        return self.object_name

class ClientsInSystemMonitor(models.Model):
    id_in_system_monitor = models.CharField(max_length=200, blank=True, null=True, db_comment='Id клиента в системе мониторинга')
    name_in_system_monitor = models.CharField(max_length=200, blank=True, null=True, db_comment='Имя клиента в системе мониторинга ')
    owner_id_sys_mon = models.CharField(max_length=200, blank=True, null=True, db_comment='Id хозяина в системе мониторинга')
    system_monitor = models.ForeignKey('MonitoringSystem', models.DO_NOTHING, blank=True, null=True, db_comment='Id системы мониторинга ')
    client = models.ForeignKey(Contragents, models.DO_NOTHING, blank=True, null=True, db_comment='id клиента')

    class Meta:
        managed = False
        db_table = 'clients_in_system_monitor'


class Devices(models.Model):
    class Owner(models.IntegerChoices):
        ME = 1, 'Мы'
        CLIENT = 0, 'Клиент'

    device_id = models.AutoField(primary_key=True)
    device_serial = models.CharField(
            max_length=100,
            blank=False, 
            null=False, 
            db_comment='Серийный номер устройства',
            verbose_name='Серийный номер устройства',
            unique=True
            )
    device_imei = models.CharField(
            max_length=60, 
            blank=False,
            null=False, 
            db_comment='IMEI устройства',
            verbose_name='IMEI устройства',
            unique=True,
            )
    client_name = models.CharField(
            max_length=300,
            blank=True,
            null=True,
            db_comment='Имя клиента',
            verbose_name='Имя клиента'
            )
    terminal_date = models.DateTimeField(
            blank=False,
            null=True, 
            db_comment='Дата программирования терминала',
            verbose_name='Дата программирования терминала',
            )
    devices_brand = models.ForeignKey(
            'DevicesBrands', 
            models.DO_NOTHING,
            blank=False, 
            null=True, 
            db_comment='ID Модели устройства ',
            verbose_name='Модель устройства '
            )
    name_it = models.CharField(
            max_length=50, 
            blank=True,
            null=True, 
            db_comment='Имя програмировавшего терминал',
            verbose_name='Имя програмировавшего терминал',
            )
    sys_mon = models.ForeignKey(
            'MonitoringSystem',
            models.DO_NOTHING,
            blank=False,
            null=True, 
            db_comment='ID системы мониторинга',
            verbose_name='Система мониторинга',
            )
    contragent = models.ForeignKey(
            Contragents, 
            models.DO_NOTHING,
            blank=False,
            null=True, 
            db_comment='ID контрагента',
            verbose_name='Контрагент',
            )
    coment = models.CharField(
            max_length=270,
            blank=True,
            null=True, 
            db_comment='Коментарии',
            verbose_name='Коментарии',
            )
    itprogrammer = models.ForeignKey(
            AuthUser, 
            models.DO_NOTHING, 
            blank=False, 
            null=True,
            verbose_name='Программист',
            )
    device_owner = models.IntegerField(
            blank=True,
            null=True,
            db_comment='Владелец терминала (мы или клиент)',
            verbose_name='Мы или клиент',
            choices=Owner.choices
            )


    class Meta:
        managed = False
        db_table = 'devices'
        verbose_name = 'Терминал'
        verbose_name_plural = '3__Терминалы'


    def __str__(self):
        return self.device_serial

class DevicesBrands(models.Model):
    name = models.CharField(
            max_length=200, 
            blank=True, 
            null=True,
            verbose_name='Модель устройства',
            )
    devices_vendor = models.ForeignKey(
            'DevicesVendor', 
            models.DO_NOTHING, 
            blank=True, 
            null=True,
            db_comment='Id Вендора терминалов',
            verbose_name='Фирма',
            )

    class Meta:
        managed = False
        db_table = 'devices_brands'
        verbose_name = 'Модель устройства'
        verbose_name_plural = '7__Модели устройств'

    def __str__(self):
        return self.name

class DevicesCommands(models.Model):

    class Methods(models.TextChoices):
        SMS = 'SMS'
        TCP = 'TCP'
        ANY = 'Любой'

    command = models.CharField(max_length=100, blank=True, null=True)
    device_brand = models.ForeignKey(
            DevicesBrands,
            models.RESTRICT,
            blank=True, 
            null=True,
            db_comment='Id Модели устройства',
            verbose_name='Модель устройства',
            db_column='device_brand'
            )
    method = models.CharField(
            max_length=10, 
            blank=True, 
            null=True,
            choices=Methods.choices,
            verbose_name='Метод отправки',
            )
    description = models.CharField(
            max_length=300,
            blank=True,
            null=True,
            verbose_name='Описание',
    )


    class Meta:
        managed = False
        db_table = 'devices_commands'
        verbose_name = 'Команда терминала'
        verbose_name_plural = '8__Команды терминалов'

    def __str__(self):
        return self.command



class DevicesDiagnostics(models.Model):
    # Не FK: объект может быть удален, переименован или перенесен в другую СМ.
    # Для старых записей NULL не заполняется при редактировании.
    vehicle_snapshot = models.JSONField(null=True, editable=False, verbose_name='ТС при диагностике')

    def save(self, *args, **kwargs):
        if self._state.adding and self.vehicle_snapshot is None:
            from .diagnostic_vehicle import DiagnosticVehicles
            self.vehicle_snapshot = DiagnosticVehicles(self.device).snapshot()
        super().save(*args, **kwargs)

    @property
    def monitoring_system(self):
        data = self.vehicle_snapshot
        if data is not None:
            if not data.get('object_id'):
                return 'Не определена'
            return data.get('system_name') or 'Не указана'
        # У старых диагностик без снимка доступна только СМ терминала.
        system = self.device.sys_mon
        name = (system.mon_sys_name or '').strip() if system else ''
        return name or 'Не указана'

    @property
    def vehicle_name(self):
        data = self.vehicle_snapshot
        if data is None:
            return 'Не зафиксировано'
        if data.get('object_id'):
            return data.get('object_name') or f"Объект № {data['object_id']}"
        return {
            'no_imei': 'IMEI не указан',
            'no_match': 'По IMEI объекты не найдены',
            'unknown': 'Не удалось определить ТС',
        }.get(data.get('selection'), 'Не зафиксировано')

    class DeviceBringChoices(models.IntegerChoices):
        from_CLIENT = 0, 'от Клиента'
        from_REPAIR = 1, 'после Ремонта'

    class DeviceTransferChoices(models.IntegerChoices):
        get_CLIENT = 0, 'к Клиенту'
        get_REPAIR = 1, 'в Ремонт'
        get_REPLACE = 2, 'на Замену'

    device = models.ForeignKey(
            Devices, 
            models.DO_NOTHING, 
            db_comment='Отношение к терминалам',
            verbose_name='Серийный номер терминала',
            )
    programmer = models.ForeignKey(
            AuthUser,
            models.DO_NOTHING, 
            db_comment='Отношение к программистам',
            verbose_name='Программист',
            )
    brought = models.IntegerField(
            db_comment='Принесён:\r\n0-от клиента\r\n1-после ремонта',
            verbose_name='Принесён от',
            choices=DeviceBringChoices.choices,
            )

    accept_date = models.DateTimeField(
            db_comment='Дата приёма',
            verbose_name='Дата приёма',
            )
    transfer_date = models.DateTimeField(
            blank=True, 
            null=True,
            db_comment='Дата передачи',
            verbose_name='Дата передачи',
            )
    whom_tranfer = models.IntegerField(
            blank=True, 
            null=True, 
            db_comment='Куда отдан:\r\n0 - клиенту\r\n1 - в ремонт',
            verbose_name='Куда отдан',
            choices=DeviceTransferChoices.choices,
            )
    USB_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Подключение по USB',
            verbose_name='Подключение по USB',
            )
    USB_comment = models.CharField(
            null=True,
            blank=True,
            max_length=60,
            db_comment='Подключение по USB',
            verbose_name='Подключение по USB',
            )
    PWR_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Основное питание',
            verbose_name='Основное питание',
            )
    PWR_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Основное питание',
            verbose_name='Основное питание',
            )
    PWR_AKB_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Резервное питание',
            verbose_name='Резервное питание',
            )
    PWR_AKB_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Резервное питание',
            verbose_name='Резервное питание',
            )
    FIRMWARE_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Прошивка',
            verbose_name='Прошивка',
            )
    FIRMWARE_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Прошивка',
            verbose_name='Прошивка',
            )
    SATS_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Наличие спутников',
            verbose_name='Наличие спутников',
            )
    SATS_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Наличие спутников',
            verbose_name='Наличие спутников',
            )
    GSM_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Наличие GSM сигнала',
            verbose_name='Наличие GSM сигнала',
            )
    GSM_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Наличие GSM сигнала',
            verbose_name='Наличие GSM сигнала',
            )
    ONLINE_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Терминал онлайн',
            verbose_name='Терминал онлайн',
            )
    ONLINE_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Терминал онлайн',
            verbose_name='Терминал онлайн',
            )
    P485_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Порт 485 (по необходимости)',
            verbose_name='Порт 485 (по необходимости)',
            )
    P485_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Порт 485 (по необходимости)',
            verbose_name='Порт 485 (по необходимости)',
            )
    DIGIT_PORT_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Цифровые входы',
            verbose_name='Цифровые входы',
            )
    DIGIT_PORT_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Цифровые входы',
            verbose_name='Цифровые входы',
            )
    ANALOG_PORT_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Аналоговые входы',
            verbose_name='Аналоговые входы',
            )
    ANALOG_PORT_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='Аналоговые входы',
            verbose_name='Аналоговые входы',
            )
    GSM_antenna_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='GSM антенна',
            verbose_name='GSM антенна',
            )
    GPS_antenna_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='GPS антенна',
            verbose_name='GPS антенна',
            )
    CABEL_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='Разъем питания',
            verbose_name='Разъем питания',
            )
    SIM_check = models.BooleanField(
            default=False,
            blank=True,
            null=False,
            db_comment='SIM-карта',
            verbose_name='SIM-карта',
            )
    SIM_comment = models.CharField(
            null=True,blank=True,
            max_length=60,
            db_comment='',
            verbose_name='',
            )
    comment = models.CharField(
        max_length=300, 
        db_comment='Заключение',
        verbose_name='Заключение',
        )


    class Meta:
        managed = False
        db_table = 'devices_diagnostics'
        db_table_comment = 'Диагностика терминалов'
        verbose_name = 'Диагностика терминала'
        verbose_name_plural = '5__Диагностика терминалов'

    def __str__(self):
        return self.device.device_serial



class DevicesVendor(models.Model):
    vendor_name = models.CharField(max_length=35, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'devices_vendor'
        verbose_name = 'Фирма терминалов'
        verbose_name_plural = '6__Фирмы терминалов'

    def __str__(self):
        return self.vendor_name

class DjangoAdminLog(models.Model):
    action_time = models.DateTimeField(verbose_name='Время действия')
    object_id = models.TextField(blank=True, null=True)
    object_repr = models.CharField(max_length=200, verbose_name='Объект')
    action_flag = models.PositiveSmallIntegerField(verbose_name='Флаг действия')
    change_message = models.TextField(verbose_name='Изменения')
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING, blank=True, null=True, verbose_name="Тип")
    user = models.ForeignKey(AuthUser, models.DO_NOTHING, verbose_name='Пользователь')


    class Meta:
        managed = False
        db_table = 'django_admin_log'
        verbose_name = 'Лог администрирования'
        verbose_name_plural = 'Логи администрирования'



class DjangoContentType(models.Model):
    app_label = models.CharField(max_length=100)
    model = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'django_content_type'
        unique_together = (('app_label', 'model'),)
        verbose_name = 'Тип контента'
        verbose_name_plural = 'Типы контента'

    def __str__(self):
        return self.model

    


class DjangoMigrations(models.Model):
    id = models.BigAutoField(primary_key=True)
    app = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    applied = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_migrations'


class DjangoSession(models.Model):
    session_key = models.CharField(primary_key=True, max_length=40)
    session_data = models.TextField()
    expire_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_session'



class EquipmentWarehouse(models.Model):

    class AvailabilityChoices(models.IntegerChoices):
        NO = 0, 'Нет в наличии'
        YES = 1 , 'В наличии'

    class AffiliationChoices(models.IntegerChoices):
        service = 0, 'Сервис'
        monitoring = 1, 'Мониторинг'

    id_unit = models.BigAutoField(primary_key=True, db_comment='Идентификатор записи')
    add_date = models.DateTimeField(
            db_comment='Время регистрации добавления товара на склад',
            verbose_name='Время прихода на склад',
            )
    serial_number = models.CharField(
            unique=True,
            max_length=200,
            db_comment='Серийный номер',
            verbose_name='Серийный номер',
            )
    availability = models.IntegerField(
            db_comment='Наличие на складе\r\n0- нет в наличии\r\n1- в наличии',
            verbose_name='Наличие на складе',
            choices=AvailabilityChoices.choices,
            )
    terminal_model = models.ForeignKey(
            DevicesBrands, 
            models.DO_NOTHING, 
            blank=True, 
            null=True, 
            db_comment='Реляционный id device',
            verbose_name='Модель терминала',
            )
    sensor = models.ForeignKey(
            'SensorBrands', 
            models.DO_NOTHING,
            blank=True,
            null=True,
            db_comment='Реляция id',
            verbose_name='Датчик',
            )
    delivery_date = models.DateTimeField(
            blank=True, 
            null=True,
            db_comment='Дата выдачи',
            verbose_name='Дата выдачи',
            )
    client = models.ForeignKey(
            Contragents, 
            models.DO_NOTHING,
            blank=True, 
            null=True, 
            db_comment='Клиент как в 1С',
            verbose_name='Клиент',
            )
    comment = models.CharField(
            max_length=300, 
            blank=True,
            null=True,
            db_comment='Комментарии',
            )
    whom_issued = models.CharField(
            max_length=300,
            db_comment='Кому выдан',
            verbose_name='Кому выдан',
            )
    affiliation = models.IntegerField(
            db_comment='Принадлежность к подразделению:\r\n0-Сервис\r\n1- мониторинг',
            verbose_name='Принадлежность к подразделению',
            choices=AffiliationChoices.choices,
            )

    class Meta:
        managed = False
        db_table = 'equipment_warehouse'
        db_table_comment = 'Таблица склада'
        verbose_name = 'Склад'
        verbose_name_plural = 'Склады'

    def __str__(self):
        return self.serial_number



class GlobalLogging(models.Model):
    class SysChoices(models.IntegerChoices):
        glonass = 1, "Glonasssoft"
        fort = 2, "Fort monitor"
        wialonhost = 3, "Wialon hosting"
        wialonlocal = 4, "Wialon local"
        era = 5, "Era"
        scout = 6, "Scout"
        null = 0, "В 1с"

    class ActionChoices(models.TextChoices):
        create = "add", "Создание"
        update = "update", "Изменение"
        delete = "delete", "Удаление"

    class ValuesChoices(models.TextChoices):
        no_name = "0", "Небыло такого"
        new = "1", "Новый не на абонентке"
        test = "2", "Тесовый не на абонентке"
        abon = "3", "На абонентке с госномером"
        vait_abon = "4", "Ждёт перевода не на абонентке"
        stop_abon = "5", "Приостановлен не на абонентке"
        perev = "6", "Переведенный не на абонентке"
        deact = "7", "Деактивирован"



    section_type = models.CharField(
            max_length=50,
            verbose_name='Тип секции',
            )
    edit_id = models.IntegerField()
    field = models.CharField(
            max_length=50,
            verbose_name='Поле',
            )
    old_value = models.CharField(
            max_length=255, 
            blank=True,
            null=True,
            verbose_name='Старое значение',
            )
    new_value = models.CharField(
            max_length=255, 
            blank=True,
            null=True,
            verbose_name='Новое значение',
            )
    change_time = models.DateTimeField(
            blank=True, 
            null=True,
            verbose_name='Время изменения',
            )
    sys_id = models.IntegerField(
            blank=True,
            null=True,
            verbose_name='ID системы',
            choices=SysChoices.choices
            )
    action = models.CharField(
            max_length=100, 
            blank=True, 
            null=True, 
            choices=ActionChoices.choices,
            verbose_name='Действие',
            )

    class Meta:
        managed = False
        db_table = 'global_logging'
        verbose_name = 'Лог изменений'
        verbose_name_plural = 'Логи изменений'

    def __str__(self):
        return self.section_type

    #если sys_id = 1 - система мониторинга
    def get_sys_name(self):
        if self.sys_id == 1:
            return 'Глонасс'
        if self.sys_id == 2:
            return 'Форт'
        if self.sys_id == 3:
            return 'ВиалонХост'
        if self.sys_id == 4:
            return 'ВиалонЛокал'
        if self.sys_id == 5:
            return 'Эра'
        if self.sys_id == 6:
            return 'Скаут'
        else:
            return 'Изменения в 1С'

    def get_action(self):
        if self.action == 'update':
            return 'Изменено'
        if self.action == 'add':
            return 'Добавлено'
        if self.action == 'delete':
            return 'Удалено'


class GuaranteeTerms(models.Model):
    gt_id = models.AutoField(primary_key=True, db_comment='ID гарантийного срока')
    gt_term = models.IntegerField(blank=True, null=True, db_comment='Срок гарантии (дней)')
    gt_type = models.CharField(max_length=255, blank=True, null=True, db_comment='Тип гарантии')

    class Meta:
        managed = False
        db_table = 'guarantee_terms'


class Holdings(models.Model):
    holding_id = models.AutoField(primary_key=True)
    holding_name = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'holdings'


class MonitoringSystem(models.Model):
    mon_sys_id = models.AutoField(primary_key=True)
    mon_sys_name = models.CharField(
            max_length=60,
            blank=True,
            null=True,
            db_comment='Название системы мониторинга',
            verbose_name='Название системы мониторинга',
            )
    mon_sys_obj_price_suntel = models.IntegerField(
            blank=True,
            null=True,
            db_comment='Стоимость объекта для Сантел',
            verbose_name='Стоимость объекта для Сантел',
            )
    mon_sys_ca_obj_price_default = models.IntegerField(
            blank=True,
            null=True,
            db_comment='Базовая стоимость объекта для Контрагента',
            verbose_name='Базовая стоимость объекта для Контрагента',
            )
    mon_url = models.CharField(
            max_length=200,
            blank=True,
            null=True,
            db_comment='Адресс Системы мониторинга',
            verbose_name='Адресс системы мониторинга',
            )

    class Meta:
        managed = False
        db_table = 'monitoring_system'
        verbose_name = 'Система мониторинга'
        verbose_name_plural = 'Системы мониторинга'

    def __str__(self):
        return self.mon_sys_name

class ObjectRetranslators(models.Model):

    class ProtocolChoices(models.IntegerChoices):
        egts = 1, "EGTS"
        wialon_retranslator = 2, "Wialon retranslator"
        wialon_ips = 3, "Wialon IPS"

    retranslator_id = models.AutoField(primary_key=True)
    retranslator_name = models.CharField(max_length=50, blank=True, null=True, verbose_name='Название тетрансляции')
    retranslator_suntel_price = models.IntegerField(blank=True, null=True, verbose_name='Цена для Сантел')
    retranslator_ca_price = models.IntegerField(blank=True, null=True, verbose_name='Цена для Клиента')
    retrans_adres = models.CharField(max_length=200, blank=True, null=True, verbose_name='Адресс ретранслятора')
    retrans_protocol = models.SmallIntegerField(
            blank=True,
            null=False,
            db_comment='Протокол ретранслятора',
            verbose_name='Протокол ретранслятора',
            choices=ProtocolChoices.choices,
            )


    class Meta:
        managed = False
        db_table = 'object_retranslators'
        verbose_name = 'Ретрансляция'
        verbose_name_plural = 'Ретрансляции'

    def __str__(self):
        return self.retranslator_name


class ObjectSensors(models.Model):


    class SensorTypeChoices(models.IntegerChoices):
        level = 1, "ДУТ"
        temperature = 2, "Температуры"
        tilt = 3, "Наклона"

    class SensorTechnologyChoices(models.IntegerChoices):
        analog = 1, "АНАЛОГОВЫЙ"
        digital = 2, "ЦИФРОВЫЙ"
        frequency = 3, "ЧАСТОТНЫЙ"


    sensor_id = models.AutoField(primary_key=True)
    sensor_type = models.IntegerField(
            db_comment='Тип датчика:\r\n1ДУТ, 2Температуры3наклона',
            verbose_name='Тип датчика',
            choices=SensorTypeChoices.choices,
            )
    sensor_model = models.ForeignKey(
            'SensorBrands', 
            models.DO_NOTHING, 
            blank=True,
            null=True,
            db_comment='Модель датчика к моделям',
            verbose_name='Модель датчика',
            )

    sensor_technology = models.IntegerField(
            db_comment='Подтип датчика:\r\n1аналоговый,2цифровой,\r\n3частотный',
            verbose_name='Подтип датчика',
            choices=SensorTechnologyChoices.choices,
            )
    sensor_connect_type = models.CharField(
            max_length=255,
            blank=True, 
            null=True,
            db_comment='Тип подключения',
            )
    client = models.ForeignKey(
            Contragents, 
            models.DO_NOTHING,
            blank=True, 
            null=True,
            db_comment='Связь с id Клиента',
            verbose_name='Клиент',
            )
    sensor_serial = models.CharField(
            unique=True,
            max_length=100,
            blank=True,
            null=True,
            db_comment='Серийный номер датчика',
            verbose_name='Серийный ноdevice_serialмер',
            )
    name_installer = models.CharField(
            max_length=150, 
            blank=True, 
            null=True,
            db_comment='Имя монтажника',
            verbose_name='Имя монтажника',
            )
    installer_id = models.IntegerField(
            blank=True,
            null=True,
            db_comment='Id монтажника',
            verbose_name='ID монтажника',
            )

    class Meta:
        managed = False
        db_table = 'object_sensors'
        verbose_name = 'Датчик'
        verbose_name_plural = 'Датчики'

    def __str__(self):
        return self.sensor_vendor_model


class ObjectStatuses(models.Model):
    status_id = models.AutoField(primary_key=True)
    status = models.CharField(
            max_length=50,
            blank=True,
            null=True,
            verbose_name='Статус',
            )
    abon_bool = models.IntegerField(db_comment='На абонентке или нет')

    class Meta:
        managed = False
        db_table = 'object_statuses'
        verbose_name = 'Статус'
        verbose_name_plural = 'Статусы'

    def __str__(self):
        return self.status

class ObjectVehicles(models.Model):
    vehicle_id = models.AutoField(primary_key=True)
    vehicle_object = models.ForeignKey(CaObjects, models.DO_NOTHING, blank=True, null=True)
    vehicle_ca = models.ForeignKey(Contragents, models.DO_NOTHING, blank=True, null=True)
    vehicle_vendor_name = models.CharField(max_length=255, blank=True, null=True)
    vehicle_vendor_model = models.CharField(max_length=255, blank=True, null=True)
    vehicle_year_of_manufacture = models.CharField(max_length=255, blank=True, null=True)
    vehicle_gos_nomer = models.CharField(max_length=255, blank=True, null=True)
    vehicle_gos_nomer_region = models.CharField(max_length=255, blank=True, null=True)
    vehicle_type = models.CharField(max_length=255, blank=True, null=True)
    vehicle_vin = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'object_vehicles'

class SensorBrands(models.Model):
    name = models.CharField(max_length=200, db_comment='Название модели')
    sensor_vendor = models.ForeignKey('SensorVendor', models.DO_NOTHING, db_comment='Связь к Фирме изготовителя')

    class Meta:
        managed = False
        db_table = 'sensor_brands'
        db_table_comment = 'Таблица моделей датчиков'
        verbose_name = 'Модель датчика'
        verbose_name_plural = 'Модели датчиков'

    def __str__(self):
        return self.name

class SensorVendor(models.Model):
    name = models.CharField(max_length=200, db_comment='Имя производителя')

    class Meta:
        managed = False
        db_table = 'sensor_vendor'
        db_table_comment = 'Производители датчиков'
        verbose_name = 'Производитель датчиков'
        verbose_name_plural = 'Производители датчиков'

    def __str__(self):
        return self.name


class SimCards(models.Model):
    class Owner(models.IntegerChoices):
        ME = 1, 'Мы'
        CLIENT = 0, 'Клиент'
    class Status(models.IntegerChoices):
        ACTIVE = 1, 'Активна'
        DELETE = 0, 'Списана'
        STOP = 2, 'Приостановлена'
        INITIAL_BLOCKING = 3, 'Первоночальная блокировка'
        DEF_STATUS = 4, 'Статус не известен'
        SESON_STATUS = 5, 'Сезонная блокировка'

    sim_id = models.AutoField(primary_key=True)
    sim_iccid = models.CharField(
            max_length=40, 
            blank=True,
            null=True, 
            db_comment='ICCID',
            verbose_name='ICCID',
            unique=True,
            validators=[validate_sim_iccid_number]
            )
    sim_tel_number = models.CharField(
            max_length=40, 
            blank=True, 
            null=True, 
            db_comment='телефонный номер сим',
            verbose_name='Телефонный номер',
            validators=[validate_sim_tel_number]
            )
    client_name = models.CharField(
            max_length=270, 
            blank=True,
            null=True, 
            db_comment='Имя клиента',
            verbose_name='Имя клиента'
            )
    sim_cell_operator = models.ForeignKey(
            CellOperator, 
            models.DO_NOTHING,
            db_column='sim_cell_operator',
            blank=True,
            null=True,
            db_comment='Сотовый оператор(надо по ID)',
            verbose_name='Сотовый оператор'
            )
    sim_owner = models.IntegerField(
            blank=True,
            null=True,
            db_comment='Владелец сим (мы или клиент)',
            verbose_name='Мы или клиент',
            choices=Owner.choices
            )
    sim_device = models.ForeignKey(Devices, models.DO_NOTHING, blank=True, null=True, db_comment='ID к девайсам(devices)')
    sim_date = models.DateTimeField(
            blank=True, 
            null=True, 
            db_comment='Дата регистрации сим',
            verbose_name='Дата регистрации сим',
            )
    status = models.IntegerField(
            blank=True,
            null=True, 
            db_comment='Активность симки',
            verbose_name='Активность симки',
            choices=Status.choices
            )
    terminal_imei = models.CharField(
            max_length=25, 
            blank=True,
            null=True,
            db_comment='IMEI терминала в который вставлена симка',
            verbose_name='IMEI терм.',
            )
    contragent = models.ForeignKey(
            Contragents, 
            models.DO_NOTHING, 
            blank=True,
            null=True, 
            db_comment='ID контрагента',
            verbose_name='Контрагент в 1С',
            )
    ca_uid = models.CharField(max_length=100, blank=True, null=True, db_comment='Уникальный id контрагента')
    itprogrammer = models.ForeignKey(
            AuthUser, 
            models.DO_NOTHING, 
            blank=True,
            null=True, 
            db_comment='ID сотрудника програмировавшего терминал',
            verbose_name='Сотрудник',
            )
    block_start = models.DateTimeField(
            blank=True, 
            null=True, 
            db_comment='Дата блокировки сим',
            verbose_name='Дата блокировки сим',
            )
    class Meta:
        managed = False
        db_table = 'sim_cards'
        verbose_name = 'Симкарта'
        verbose_name_plural = '4__Симкарты'

    def __str__(self):
        return self.sim_iccid


class TransferClient(models.Model):
    class Status(models.IntegerChoices):
        API = 0, 'API'
        SMS = 1, 'SMS'
    trans_id = models.AutoField(primary_key=True, db_comment='Id перевода')
    client = models.ForeignKey(Contragents, models.DO_NOTHING, db_comment='Id клиента', verbose_name='Имя клиента')
    tranfer_sys_mon = models.ForeignKey(MonitoringSystem, models.DO_NOTHING, db_comment='Id системы мониторинга на которую нужен перевод.', verbose_name='На какую систему мониторинга.')
    start_trans = models.DateTimeField(db_comment='Начало перевода', verbose_name='Начало действия перевода',)
    end_trans = models.DateTimeField(db_comment='Окончание перевода', verbose_name='Конец действия перевода',)
    terminal_command = models.CharField(max_length=200, db_comment='Команда терминала', verbose_name='Команда терминала',)
    command_type = models.IntegerField(db_comment='Тип комманды через что отправлять: 0 - API, 1 - sms', choices=Status.choices, verbose_name='Метод перепрограммирования терминала' )
    device_model = models.ForeignKey(DevicesBrands, models.DO_NOTHING, db_comment='Id модели терминала', verbose_name='Модель терминала',)
    current_sys_mon = models.ForeignKey(MonitoringSystem, models.DO_NOTHING, db_column='current_sys_mon', related_name='transferclient_current_sys_mon_set', db_comment='Текущая система мониторинга(с какой системы перевести)', verbose_name='Из какой системы переводить',)

    class Meta:
        managed = False
        db_table = 'transfer_client'
        verbose_name = 'Перевод клиентов'
        verbose_name_plural = 'Переводы клиентов'
    def __str__(self):
        return self.client.ca_name

class GroupObjectRetrans(models.Model):
    id_group = models.AutoField(primary_key=True, db_comment='Айдишник')
    obj = models.ForeignKey(
            CaObjects, 
            models.DO_NOTHING,
            db_comment='Айдишник объекта',
            verbose_name='Объект',
            )
    retr = models.ForeignKey(
            'ObjectRetranslators', 
            models.DO_NOTHING, 
            db_comment='Айдишник ретранслятора',
            verbose_name='Ретрансляция',
            )

    @property
    def client_name(self):
        if self.obj_id is None:
            return "Клиент не найден"
        return self.obj.contragent.ca_name

    class Meta:
        managed = False
        db_table = 'group_object_retrans'
        db_table_comment = 'Таблица для сведения объектов и ретрансляторов'
        verbose_name = 'Привязка объектов к ретрансляторам'
        verbose_name_plural = 'Привязки объектов к рентрансляторам'


class OnecContracts(models.Model):
    contract_id = models.AutoField(primary_key=True)
    name_contract = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='НаименованиеДоговора',
            verbose_name='Наименование договора',
            )
    contract_number = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='НомерДоговора',
            verbose_name='Номер договора',
            )
    contract_date = models.DateField(
            blank=True, 
            null=True, 
            db_comment='ДатаДоговора',
            verbose_name='Дата договора',
            )
    contract_status = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='Статус',
            verbose_name='Статус',
            )
    organization = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='Организация',
            verbose_name='Организация',
            )
    partner = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='Партнер',
            verbose_name='Партнер',
            )
    counterparty = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='Контрагент',
            verbose_name='Контрагент',
            )
    contract_commencement_date = models.DateField(
            blank=True, 
            null=True, 
            db_comment='ДатаНачалаДоговора',
            verbose_name='Дата начала договора',
            )
    contract_expiration_date = models.DateField(
            blank=True, 
            null=True, 
            db_comment='ДатаОкончанияДоговора',
            verbose_name='Дата окончания договора',
            )
    contract_purpose = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='Цель',
            verbose_name='Цель',
            )
    type_calculations = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='ВидРасчетов',
            verbose_name='Вид расчетов',
            )
    category = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='Категория',
            verbose_name='Категория',
            )
    manager = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='Менеджер',
            verbose_name='Менерджер',
            )
    subdivision = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='Подразделение',
            verbose_name='Подразделение',
            )
    contact_person = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='КонтактноеЛицо',
            verbose_name='Контактное лицо',
            )
    organization_bank_account = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='БанковскийСчетОрганизации',
            verbose_name='Банковский счет организации',
            )
    counterparty_bank_account = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='БанковскийСчетКонтрагента',
            verbose_name='Банковский счет контрагента',
            )
    detailed_calculations = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='ДетализацияРасчетов',
            verbose_name='Детализация расчетов',
            )
    unique_partner_identifier = models.CharField(
            max_length=100,
            blank=True,
            null=True,
            db_comment='УникальныйИдентификаторПартнера',
            )
    ok_desk_id = models.IntegerField(
            blank=True,
            null=True,
            db_comment='ID в ОК-деск',
            verbose_name='ID в ОК-деск',
            )
    class Meta:
        managed = False
        db_table = 'onec_contracts'
        verbose_name = 'Договоры'
        verbose_name_plural = 'Договоры'


class InfoServObj(models.Model):

    class Counter(models.IntegerChoices):
        FLASH = 0, 'Мгновенно'
        DAY = 1, 'За предыдущий день'
        WEEK = 2, 'За неделю'
        MONTH = 3, 'За предыдущий месяц'

    class Stelth(models.IntegerChoices):
        AUTO = 0, 'Отправка без проверки'
        CHECK = 1, 'Проверить ИТ специалистом'

    class Sends(models.IntegerChoices):
        OKDESK = 0, 'В ОКДЕСК'
        MAIL = 1, 'НА ПОЧТУ'

    serv_obj_id = models.AutoField(primary_key=True, db_comment='ID подписки')
    serv_obj_sys_mon = models.ForeignKey(CaObjects, models.DO_NOTHING, db_comment='Внутренний ID объекта\r\nБазы данных из СМ',verbose_name='Объект')
    info_obj_serv = models.ForeignKey('InformationServices', models.DO_NOTHING, db_comment='ID ведёт сервисам', verbose_name='Сервис')
    subscription_start = models.DateTimeField(db_comment='Время начала подписки', verbose_name='Время начала подписки')
    subscription_end = models.DateTimeField(blank=True, null=True, db_comment='Время окончания подписки', verbose_name='Время окончания подписки')
    tel_num_user = models.CharField(max_length=11, blank=True, null=True, db_comment='Телефонный номер с которого созданна услуга', verbose_name='Телефонный номер на кого подписка')
    service_counter = models.IntegerField(db_comment='СЧЁТЧИК услуг\r\n0- мгновенно\r\n1-раз в день\r\n2-раз в неделю\r\n3-раз в месяц', verbose_name='Переодичность сработки отчёта',choices=Counter.choices)
    stealth_type = models.IntegerField(db_comment='0 - автоматический\r\n1 - с проверкой', verbose_name='Автоматизм отправки', choices=Stelth.choices)
    monitoring_sys = models.ForeignKey('MonitoringSystem', models.DO_NOTHING, db_column='monitoring_sys', db_comment='Система мониторинга', verbose_name='Система мониторинга')
    sys_id_obj = models.CharField(max_length=100, db_comment='ID объекта в системе мониторинга', verbose_name='ИД в системе мониторинга')
    sys_login = models.CharField(max_length=100, db_comment='Логин пользователя от системы мониторинга',verbose_name='Логин пользователя')
    sys_password = models.CharField(max_length=100, db_comment='Пароль пользователя', verbose_name='Пароль пользователя')
    send_meth = models.IntegerField(db_comment='0 - ОКДЕСК\r\n1 - ПОЧТОЙ', verbose_name='СПОСОБ ОТПРАВКИ', choices=Sends.choices)

    class Meta:
        managed = False
        db_table = 'info_serv_obj'
        db_table_comment = 'Объекты с информационными сервисами'
        verbose_name = 'Объект на сервисе'
        verbose_name_plural = 'Объекты на сервисе'

    def __str__(self):
        return self.sys_id_obj


class InfoServTarifClient(models.Model):
    tarif_client_id = models.AutoField(primary_key=True, db_comment='ИД отношений')
    tarif = models.ForeignKey('InfoServTarifs', models.DO_NOTHING, db_comment='ID Тарифа',verbose_name='Тариф')
    client = models.ForeignKey(Contragents, models.DO_NOTHING, db_comment='ID Клиента',verbose_name='Клиент')
    start_tarif = models.DateField(blank=False, null=False, db_comment='Начало тарифа', verbose_name='Дата начала тарифа')
    end_tarif = models.DateField(blank=False, null=False, db_comment='Начало тарифа', verbose_name='Дата окончания тарифа')


    class Meta:
        managed = False
        db_table = 'info_serv_tarif_client'
        db_table_comment = 'Сопоставление ТАРИФ СЕРВИСОВ КЛИЕНТ'
        verbose_name = 'Тариф по сервисам у КЛИЕНТА'
        verbose_name_plural = 'Тарифы по сервисам у КЛИЕНТА'


class InfoServTarifs(models.Model):
    tarif_id = models.AutoField(primary_key=True, db_comment='ИД тарифов')
    name = models.CharField(max_length=100, db_comment='Название тарифа',verbose_name='Название тарифа')
    price = models.IntegerField(db_comment='Цена тарифа',verbose_name='Цена тарифа')
    count = models.IntegerField(db_comment='Цена тарифа',verbose_name='Возможность подключения сервисов')


    class Meta:
        managed = False
        db_table = 'info_serv_tarifs'
        db_table_comment = 'Таблица с ТАРИФАМИ СЕРВИСОВ'
        verbose_name = 'Тариф по сервисам'
        verbose_name_plural = 'Тарифы по сервисам'

    def __str__(self):
        return self.name

class InformationServices(models.Model):
    serv_id = models.AutoField(primary_key=True, db_comment='ID Сервиса')
    serv_name = models.CharField(unique=True, max_length=100, db_comment='Название сервиса', verbose_name='Название сервиса')
    serv_price = models.IntegerField(blank=True, null=True, db_comment='Цена за сервис', verbose_name='Цена за сервис')

    class Meta:
        managed = False
        db_table = 'information_services'
        db_table_comment = 'Таблица для информационных сервисов Клиентов'
        verbose_name = 'Информационный сервис'
        verbose_name_plural = 'Информационные сервисы'

    def __str__(self):
        return self.serv_name


class OnecContacts(models.Model):
    contact_id = models.AutoField(primary_key=True, db_comment='Идентификатор Контактов')
    surname = models.CharField(max_length=50, blank=True, null=True, db_comment='Фамилия', verbose_name='Фамилия')
    name = models.CharField(max_length=50, blank=True, null=True, db_comment='Имя', verbose_name='Имя')
    patronymic = models.CharField(max_length=50, blank=True, null=True, db_comment='Отчество', verbose_name='Отчество')
    position = models.CharField(max_length=100, blank=True, null=True, db_comment='Должность', verbose_name='Должность')
    phone = models.CharField(max_length=80, blank=True, null=True, db_comment='Телефон', verbose_name='Телефон')
    mobiletelephone = models.CharField(max_length=80, blank=True, null=True, db_comment='МобТелефон', verbose_name='МобТелефон')
    email = models.CharField(max_length=80, blank=True, null=True, db_comment='ЭлПочта', verbose_name='ЭлПочта')
    unique_partner_identifier = models.CharField(max_length=200, blank=True, null=True, db_comment='УникальныйИдентификаторПартнера')
    unique_contact_identifier = models.CharField(max_length=200, blank=True, null=True, db_comment='УникальныйИдентификаторКонтактногоЛица')
    ok_desk_id = models.IntegerField(blank=True, null=True, db_comment='ИД в ОК ДЕСК')

    class Meta:
        managed = False
        db_table = 'onec_contacts'
        db_table_comment = 'Контакты'
        verbose_name = '9_Контакт 1C'
        verbose_name_plural = '9_Контакты 1C'
