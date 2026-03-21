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
    if message.date < START_TIME:
        return

    content_to_check = message.text or message.caption or ""
    if not content_to_check:
        return

    # ميزة 2: استخراج كافة الهاشتاجات الموجودة في الرسالة
    all_hashtags = re.findall(r'#\w+', content_to_check)
    
    # ميزة 3: التحقق أن الرسالة تحتوي على هاشتاج واحد فقط (شرطك الأساسي)
    if len(all_hashtags) != 1:
        return

    selected_delay = None
    matched_tag = ""

    # ====== التعديل الذكي هنا ليلقط الهاشتاج في أي مكان وبأي حالة أحرف ======
    for setting in HASHTAG_SETTINGS:
        # البحث باستخدام re.IGNORECASE لصيد السمول والكابيتال
        # واستخدام re.search للتأكد من وجوده في أي مكان (أول، نص، آخر)
        if re.search(setting['pattern'], content_to_check, re.IGNORECASE):
            selected_delay = setting['delay']
            matched_tag = setting['pattern'].replace(r'\b', '')
            break

    if selected_delay:
        try:
            logger.info(f"رصد هاشتاج وحيد {matched_tag}، الحذف بعد {selected_delay} ثانية.")
            await asyncio.sleep(selected_delay) 
            await bot.delete_message(message.chat.id, message.message_id)
            logger.info(f"تم حذف الرسالة {message.message_id} بنجاح.")
        except Exception as e:
            # تجاهل الخطأ إذا كانت الرسالة ممسوحة يدوياً بالفعل
            if "message to delete not found" not in str(e):
                logger.error(f"فشل الحذف: {e}")

# ==========================================
# الوظيفة الثانية: أمر "امسح" للمطورين
# ==========================================
@bot.message_handler(func=lambda message: message.text == 'امسح')
async def ask_for_link(message):
    if message.from_user.username in ADMINS:
        awaiting_link[message.from_user.id] = True
        await bot.reply_to(message, "أرسل رابط الرسالة الآن وسأقوم بحذفها فوراً.")

@bot.message_handler(func=lambda message: awaiting_link.get(message.from_user.id, False))
async def process_link_and_delete(message):
    link = message.text
    awaiting_link[message.from_user.id] = False
    pattern = r"https?://t\.me/(?:c/(\d+)/|([a-zA-Z0-9_]+)/)(\d+)"
    match = re.search(pattern, link)
    if match:
        try:
            p_id, u_name, m_id = match.groups()
            chat_id = int(f"-100{p_id}") if p_id else f"@{u_name}"
            await bot.delete_message(chat_id, int(m_id))
            await bot.reply_to(message, "✅ تم المسح.")
        except Exception as e:
            await bot.reply_to(message, f"❌ خطأ: `{e}`")

# ==========================================
# نظام التشغيل الآمن 24/7
# ==========================================
async def main():
    print("🚀 البوت يعمل الآن (رادار شامل لكل الحالات)...")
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
]

awaiting_link = {}

# ==========================================
# الوظيفة الأولى: الحذف التلقائي (المطور: هاشتاج واحد + رسائل جديدة فقط)
# ==========================================
@bot.channel_post_handler(func=lambda message: True, content_types=['text', 'photo', 'video', 'document', 'audio', 'voice', 'animation'])
async def auto_delete_hashtag(message):
    # ميزة 1: تجاهل الرسائل القديمة التي أرسلت قبل تشغيل البوت
    # [تم التجميد] لكي لا يفوت أي رسالة جديدة أو متأخرة
    # if message.date < START_TIME:
    #     return

    content_to_check = message.text or message.caption or ""
    if not content_to_check:
        return

    # ميزة 2: استخراج كافة الهاشتاجات الموجودة في الرسالة
    all_hashtags = re.findall(r'#\w+', content_to_check)
    
    # ميزة 3: التحقق أن الرسالة تحتوي على هاشتاج واحد فقط
    # [تم التجميد] لكي يصطاد الهاشتاج حتى لو كان في نص طويل أو معه هاشتاجات أخرى
    # if len(all_hashtags) != 1:
    #     return

    selected_delay = None
    matched_tag = ""

    # الهاشتاج الفعلي الموجود في الرسالة
    # [تم التجميد]
    # current_tag = all_hashtags[0].upper()

    # فحص الهاشتاج الوحيد
    # [تم التجميد]
    # for setting in HASHTAG_SETTINGS:
    #     # تنظيف الـ pattern من علامات الـ Regex للمقارنة المباشرة
    #     clean_pattern = setting['pattern'].replace('^', '').replace('$', '').upper()
        
    #     if current_tag == clean_pattern:
    #         selected_delay = setting['delay']
    #         matched_tag = clean_pattern
    #         break

    # ====== [الإضافة الجديدة: صائد الهاشتاجات المرن] ======
    # يبحث في كامل النص، في الأول، الوسط، أو الآخر، ويدعم السمول والكابيتال
    for setting in HASHTAG_SETTINGS:
        base_pattern = setting['pattern'].replace('^', '').replace('$', '')
        flexible_pattern = base_pattern + r'\b'
        if re.search(flexible_pattern, content_to_check, re.IGNORECASE):
            selected_delay = setting['delay']
            matched_tag = base_pattern
            break
    # ========================================================

    if selected_delay:
        try:
            logger.info(f"رصد هاشتاج {matched_tag}، الحذف بعد {selected_delay} ثانية.")
            await asyncio.sleep(selected_delay) 
            await bot.delete_message(message.chat.id, message.message_id)
            logger.info(f"تم حذف الرسالة {message.message_id} بنجاح.")
        except Exception as e:
            if "message to delete not found" not in str(e).lower():
                logger.error(f"فشل الحذف: {e}")

# ==========================================
# الوظيفة الثانية: أمر "امسح" للمطورين
# ==========================================
@bot.message_handler(func=lambda message: message.text == 'امسح')
async def ask_for_link(message):
    if message.from_user.username in ADMINS:
        awaiting_link[message.from_user.id] = True
        await bot.reply_to(message, "أرسل رابط الرسالة الآن (أو عدة روابط لمنشورات قديمة) وسأقوم بحذفها فوراً.")

@bot.message_handler(func=lambda message: awaiting_link.get(message.from_user.id, False))
async def process_link_and_delete(message):
    link = message.text
    awaiting_link[message.from_user.id] = False
    
    # [تم التجميد] النظام القديم الذي كان يمسح رابطاً واحداً فقط
    # pattern = r"https?://t\.me/(?:c/(\d+)/|([a-zA-Z0-9_]+)/)(\d+)"
    # match = re.search(pattern, link)
    # if match:
    #     try:
    #         p_id, u_name, m_id = match.groups()
    #         chat_id = int(f"-100{p_id}") if p_id else f"@{u_name}"
    #         await bot.delete_message(chat_id, int(m_id))
    #         await bot.reply_to(message, "✅ تم المسح.")
    #     except Exception as e:
    #         await bot.reply_to(message, f"❌ خطأ: `{e}`")

    # ====== [الإضافة الجديدة: مسح المنشورات القديمة دفعة واحدة] ======
    pattern = r"https?://t\.me/(?:c/(\d+)/|([a-zA-Z0-9_]+)/)(\d+)"
    matches = re.finditer(pattern, link)
    deleted = 0
    for match in matches:
        try:
            p_id, u_name, m_id = match.groups()
            chat_id = int(f"-100{p_id}") if p_id else f"@{u_name}"
            await bot.delete_message(chat_id, int(m_id))
            deleted += 1
        except:
            pass
            
    if deleted > 0:
        await bot.reply_to(message, f"✅ تم مسح {deleted} رسالة بنجاح.")
    else:
        await bot.reply_to(message, "⚠️ لم أجد روابط صحيحة.")
    # ================================================================

# ==========================================
# نظام التشغيل الآمن 24/7
# ==========================================
async def main():
    print("🚀 البوت يعمل الآن بالأوقات الجديدة (صيد شامل + مسح متعدد)...")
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
