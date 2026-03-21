import asyncio
import re
import logging
import time
from telebot.async_telebot import AsyncTeleBot

# 1. إعداد نظام مراقبة الأخطاء
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 2. التوكن الخاص بك
TOKEN = "8530806119:AAGIIAirFtUJNn41-t8dfOoCnnshZBALCRs"
bot = AsyncTeleBot(TOKEN)

# وقت تشغيل البوت (لتجاهل الرسائل القديمة)
START_TIME = time.time()

# 3. إعدادات المطورين والهاشتاجات
ADMINS = ['Q_12_T', 'levil_8']

# تم تعديل الأوقات: العادي 3 ساعات، البرو 24 ساعة، البلس 12 ساعة
# [إضافة PRO]: إزالة ^ و $ واستخدام \b ليلتقط الهاشتاج في أي مكان (أول، وسط، آخر)
HASHTAG_SETTINGS = [
    {'pattern': r'#UIPLS\b', 'delay': 43200},   # 12 ساعة
    {'pattern': r'#UIPRO\b', 'delay': 86400},   # 24 ساعة
    {'pattern': r'#UI\b', 'delay': 10800}       # 3 ساعات
]

awaiting_link = {}

# ==========================================
# الوظيفة الأولى: الحذف التلقائي (المطور: هاشتاج واحد + رسائل جديدة فقط)
# ==========================================
@bot.channel_post_handler(func=lambda message: True, content_types=['text', 'photo', 'video', 'document', 'audio', 'voice', 'animation'])
async def auto_delete_hashtag(message):
    # ميزة 1: تجاهل الرسائل القديمة التي أرسلت قبل تشغيل البوت
    # [تم التجميد]: لكي لا يفوت البوت أي رسالة تم نشرها أثناء إغلاقه أو إعادة تشغيله
    # if message.date < START_TIME:
    #     return

    content_to_check = message.text or message.caption or ""
    if not content_to_check:
        return

    # ميزة 2: استخراج كافة الهاشتاجات الموجودة في الرسالة
    all_hashtags = re.findall(r'#\w+', content_to_check)
    
    # ميزة 3: التحقق أن الرسالة تحتوي على هاشتاج واحد فقط
    # [تم التجميد]: لكي يصطاد الهاشتاج حتى لو كان هناك هاشتاجات أخرى في نفس الرسالة
    # if len(all_hashtags) != 1:
    #     return

    selected_delay = None
    matched_tag = ""

    # [إضافة PRO]: فحص مرن باستخدام re.IGNORECASE لصيد السمول والكابيتال
    for setting in HASHTAG_SETTINGS:
        if re.search(setting['pattern'], content_to_check, re.IGNORECASE):
            selected_delay = setting['delay']
            matched_tag = setting['pattern'].replace(r'\b', '')
            break

    if selected_delay:
        try:
            logger.info(f"رصد هاشتاج {matched_tag}، الحذف بعد {selected_delay} ثانية.")
            await asyncio.sleep(selected_delay) 
            await bot.delete_message(message.chat.id, message.message_id)
            logger.info(f"تم حذف الرسالة {message.message_id} بنجاح.")
        except Exception as e:
            # تجاهل الخطأ المزعج إذا كانت الرسالة محذوفة مسبقاً
            if "message to delete not found" not in str(e):
                logger.error(f"فشل الحذف: {e}")

# ==========================================
# الوظيفة الثانية: أمر "امسح" للمطورين
# ==========================================
@bot.message_handler(func=lambda message: message.text == 'امسح')
async def ask_for_link(message):
    if message.from_user.username in ADMINS:
        awaiting_link[message.from_user.id] = True
        await bot.reply_to(message, "أرسل رابط الرسالة الآن (أو عدة روابط في نفس الرسالة) وسأقوم بحذفها فوراً.")

@bot.message_handler(func=lambda message: awaiting_link.get(message.from_user.id, False))
async def process_link_and_delete(message):
    links = message.text
    awaiting_link[message.from_user.id] = False
    
    # [إضافة PRO لتنظيف القديم]: استخراج جميع الروابط من الرسالة للتعامل مع المنشورات القديمة دفعة واحدة
    pattern = r"https?://t\.me/(?:c/(\d+)/|([a-zA-Z0-9_]+)/)(\d+)"
    matches = re.finditer(pattern, links)
    
    deleted_count = 0
    for match in matches:
        try:
            p_id, u_name, m_id = match.groups()
            chat_id = int(f"-100{p_id}") if p_id else f"@{u_name}"
            await bot.delete_message(chat_id, int(m_id))
            deleted_count += 1
        except Exception as e:
            logger.error(f"فشل مسح رابط: {e}")
            
    if deleted_count > 0:
        await bot.reply_to(message, f"✅ تم مسح {deleted_count} رسالة بنجاح.")
    else:
        await bot.reply_to(message, "❌ لم أتمكن من إيجاد روابط صالحة أو حدث خطأ.")

# ==========================================
# نظام التشغيل الآمن 24/7
# ==========================================
async def main():
    print("🚀 البوت يعمل الآن (رادار شامل لأي حالة أحرف + مسح الروابط المتعددة)...")
    while True:
        try:
            await bot.polling(non_stop=True, request_timeout=90, skip_pending=True)
        except Exception as e:
            logger.error(f"خطأ اتصال: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("تم الإيقاف.")
