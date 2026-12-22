# بررسی ZIP: `TelegramBots-master.zip`

ZIP بررسی‌شده یک کتابخانهٔ Java با نام **Telegram Bot Java Library** است؛ ریشهٔ پروژه Maven چندماژوله و نسخهٔ درج‌شده در `pom.xml` برابر `10.4.0` است. مجوز آن MIT است.

## آنچه در ZIP وجود دارد

- اجزای SDK برای Bot API، long-polling و webhook؛
- کلاس‌های Bot API برای `SendAudio`, `SendVoice` و مدل‌های audio/voice؛
- مدل‌هایی برای updateهای مرتبط با وضعیت video chat.

اینها قابلیت سطح SDK برای فرستادن فایل صوتی/دریافت update هستند؛ خودشان منطق موزیک‌پلیر یا ربات آماده نیستند.

## آنچه یافت نشد

- برنامهٔ ربات قابل اجرا با فرمان‌های موسیقی/صف پخش؛
- اتصال دستیار هوشمند یا client برای مدل زبانی؛
- worker مبتنی بر MTProto برای ورود به Group Voice Chat؛
- موتور پخش تماس مانند PyTgCalls یا کد مدیریت session کاربر.

جست‌وجوی نام فایل‌ها و متن Java/XML/Markdown هیچ ماژول assistant، worker، PyTgCalls یا MTProto user client نشان نداد. اشارهٔ `SendAudio` به نمایش audio در music player تلگرام است؛ معادل پخش صدا در Voice Chat نیست.

## انتخاب پیاده‌سازی

به‌جای تغییر سورس کتابخانهٔ upstream یا جا زدن SDK به‌عنوان سرویس Railway، این مخزن یک اپ همراه مستقل می‌سازد: Bot API برای دستیار و ارسال audio؛ worker جدا برای voice-chat بر پایهٔ MTProto/PyTgCalls. ZIP اصلی برای بررسی باقی می‌ماند و تغییر نکرده است.

Build محلی سورس ZIP در Sandbox به‌علت نبود `javac` کامل نشد (`release version 17 not supported`)، نه به‌خاطر خطای اثبات‌شده در کد. کد جدید در محیط هدف Railway باید جداگانه با آزمون‌های خودش ارزیابی شود.
