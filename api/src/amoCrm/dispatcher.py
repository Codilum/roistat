from amocrm.v2 import Contact, Lead, tokens
from amocrm.v2.exceptions import NotFound
from pprint import pprint
from pydantic import BaseModel
from amocrm.v2.entity import custom_field
from .chat_relay import send_message_to_amo, link_chat_to_entity

# === ВАШИ ID ПОЛЕЙ ===
CONTACT_TG_USERNAME_ID: int = 892799
CONTACT_TG_ID: int = 896919
CONTACT_PHONE_ID: int = 16483
LEAD_ROISTAT_VISIT_ID: int = 610635


# === МОДЕЛЬ ДАННЫХ ===
class TelegramFormReceive(BaseModel):
    name: str
    phone: str
    pipeline_id: int 
    status_id: int
    roistat_visit: str
    tg_username: str | None = None
    tg_id: str | int

# === КЛАССЫ AMOCRM ===
class MyContact(Contact):
    phone = custom_field.ContactPhoneField(u'Телефон', field_id=CONTACT_PHONE_ID)
    tg_username = custom_field.TextCustomField(u'TelegramUsername_WZ', field_id=CONTACT_TG_USERNAME_ID)
    tg_id = custom_field.TextCustomField(u'tg_user_id', field_id=CONTACT_TG_ID)

class MyLead(Lead):
    roistat_visit = custom_field.TextCustomField(u'roistat', field_id=LEAD_ROISTAT_VISIT_ID)

def create_contact_and_lead(data: TelegramFormReceive):
    print(f"🚀 Начинаем обработку заявки от: {data.name}")

    # 1. ПОИСК ИЛИ СОЗДАНИЕ КОНТАКТА
    contact = None
    clean_phone = data.phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
    
    found_contacts = list(MyContact.objects.filter(query=clean_phone))
    
    if found_contacts:
        contact = found_contacts[0]
        print(f"✅ Контакт найден (ID: {contact.id}). Обновляем данные...")
    else:
        print("🆕 Контакт не найден. Создаем новый...")
        contact = MyContact()

    # Заполняем поля контакта
    contact.first_name = data.name
    contact.last_name = ''
    contact.name = data.name
    contact.phone = data.phone
    contact.tg_username = str(data.tg_username) if data.tg_username else ""
    contact.tg_id = str(data.tg_id)
    
    # Контакт нужно сохранить перед работой с тегами (хотя библиотека иногда позволяет и так, но надежнее сохранять)
    contact.save()
    
    # --- СВЯЗКА С ЧАТОМ ---
    # Сначала отправляем сообщение, чтобы инициализировать чат в amocrm
    send_message_to_amo(
        sender_id=data.tg_id,
        sender_name=data.name,
        message_text=f"Новая заявка от {data.name} (тел: {data.phone})",
        conversation_id=data.tg_id
    )
    # Привязываем чат к контакту
    link_chat_to_entity(contact.id, "contacts", data.tg_id)
    
    # Теги для контакта
    try:
        contact.tags.add("tg_bot_api")
    except Exception as e:
        print(f"⚠️ Не удалось добавить тег контакту: {e}")
        
    print(f"💾 Контакт сохранен: ID {contact.id}")

    # 2. СОЗДАНИЕ СДЕЛКИ
    print("💼 Создаем сделку...")
    lead = MyLead()
    lead.name = f"{data.name}"
    lead.price = 0
    lead.status_id = data.status_id
    lead.pipeline_id = data.pipeline_id
    # Заполняем кастомные поля
    lead.roistat_visit = data.roistat_visit
    
    # === ИСПРАВЛЕНИЕ: Сначала сохраняем сделку, чтобы получить ID ===
    lead.save()
    print(f"🎉 Сделка создана: ID {lead.id}")
    
    # Теперь, когда у сделки есть ID, можно привязывать контакт
    print("🔗 Привязываем контакт...")
    lead.contacts.append(contact)

    # Привязываем чат к сделке, чтобы чат отображался и в карточке сделки
    link_chat_to_entity(lead.id, "leads", data.tg_id)
    
    # И добавлять теги
    lead.tags.add("tg_bot_api")
    
    return contact, lead

def inspect_contact_full(contact_id):
    """Функция для проверки того, что записалось, включая чаты"""
    try:
        # 1. Получаем сам контакт
        contact = Contact.objects.get(object_id=contact_id)
        print(f"\n=== ПРОВЕРКА ЗАПИСИ: {contact.name} (ID: {contact.id}) ===")
        
        # 2. Показываем поля контакта
        print(">>> Данные контакта (custom_fields):")
        if hasattr(contact, '_data'):
            pprint(contact._data.get('custom_fields_values', []))
            
        # 3. Показываем сделки
        print("\n>>> Связанные сделки:")
        if contact.leads:
            leads = list(contact.leads)
            for lead in leads:
                print(f"  - Lead ID: {lead.id}, Name: {lead.name}")
        else:
            print("  (Связанные сделки не найдены)")

    except NotFound:
        print(f"❌ Контакт с ID {contact_id} не найден.")
