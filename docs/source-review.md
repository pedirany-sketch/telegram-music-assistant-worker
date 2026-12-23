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

## بررسی ZIP: `PediMusic_MEDIA_WORKER.zip`

این آرشیو یک music bot کامل و مبتنی بر Pyrogram/Kurigram، PyTgCalls و MongoDB است؛ صرفاً یک worker مستقل نیست. مجوز MIT پروژه حفظ حق‌نشر و متن مجوز را برای توزیع مجدد لازم می‌کند.

### قابلیت‌های موجود

- پخش audio/video از جست‌وجو یا لینک، دانلود media تلگرام، playlist و صف گروهی؛
- کنترل پخش شامل pause/resume، skip، stop، seek، loop و پنل inline؛
- presetهای EQ با FFmpeg و ساخت visualizer واکنش‌گرا؛
- دستیار `/ai` و `/ask` با زنجیرهٔ Gemini، Groq، OpenRouter و OpenAI؛
- نگاشت خودکار گروه به یکی از sessionهای دستیار، تنظیم نقش‌ها و trial گروهی.

ورودی برنامه `python -m anony` است. Bot token، یک تا نه حساب کاربری MTProto، PyTgCalls، MongoDB، صف پخش و فرمان‌ها در یک فرایند اجرا می‌شوند. `anony/core/media_worker.py` صف و رویدادهای playback را داخل همین برنامه مدیریت می‌کند؛ HTTP service مستقلی ندارد.

### سازگاری و بازبینی

آرشیو به PyTgCalls 3.0 development و NTgCalls 3 prerelease وابسته است و از APIهایی مانند `MediaStream` استفاده می‌کند. worker فعلی پروژه روی PyTgCalls 2.3.0 و API جداگانهٔ FastAPI است؛ جایگزینی مستقیم با این کد سازگار نیست. ZIP با `compileall` روی 57 فایل Python گذشت، اما build کامل و اجرای Telegram انجام نشد. فایل `sample.env` secret پرشده نداشت و اسکن الگوهای شناخته‌شدهٔ token/private key موردی پیدا نکرد.

ریسک‌های اصلی پیش از هر استفادهٔ گسترده عبارت‌اند از ناسازگاری ادعای Python `>=3.10` با f-stringهای نیازمند Python 3.12+، احتمال خطای نگاشت sessionها هنگام پیکربندی شماره‌های غیرپیوسته، کنترل‌نشدن کافی URLهای رسانهٔ ورودی، و ناسازگاری احتمالی شناسهٔ گروه در callbackهای پنل. آرشیو آزمون خودکار ندارد. Docker نیز Deno را از installer زنده و بدون pin نصب می‌کند.

### ادغام انتخابی

معماری Bot API و worker مستقل این مخزن حفظ شد. از ZIP فقط الگوی serial کردن عملیات هر گروه منتقل شد: درخواست‌های هم‌زمان `/play` و `/stop` یا `/leave` در همان chat حالا با قفل per-chat پشت سر هم اجرا می‌شوند و برای آن آزمون آفلاین اضافه شد. صف کامل، جست‌وجوی موسیقی، seek، EQ، visualizer و زنجیرهٔ چندارائه‌دهندهٔ AI هنوز وارد اپ همراه نشده‌اند؛ انتقالشان مستلزم طراحی API و کنترل‌های جداگانه و رفع ناسازگاری نسخه‌هاست.

هیچ اتصال، پیام یا فرمانی به ربات زنده ارسال نشد و هیچ secretی در Git قرار نگرفت.
