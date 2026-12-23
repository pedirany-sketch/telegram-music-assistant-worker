# Telegram Music Assistant (companion app)

یک اپ همراه مستقل برای Telegram Bot API و worker جداگانهٔ voice-chat. سورس ربات زنده تغییر داده نشده است.

## معماری و محدودهٔ قابلیت‌ها

- **`bot/`** یک سرویس Python با Telegram Bot API است: دستیار متنی با OpenAI-compatible API، و ارسال audio با قابلیت native player تلگرام. این روش فایل صوتی را به‌صورت پیام به چت می‌فرستد؛ پخش زنده داخل Group Voice Chat نیست.
- **`worker/`** یک سرویس مستقل با MTProto و PyTgCalls برای اتصال به تماس گروهی و کنترل پخش است. این سرویس با Bot API token کار نمی‌کند و برای ورود کاربر MTProto session، `API_ID` و `API_HASH` لازم دارد. دسترسی به control API آن با `WORKER_API_TOKEN` محدود می‌شود. عملیات پخش و خروج برای هر chat سریالی می‌شوند.
- **`docs/source-review.md`** بررسی هر دو ZIP را ثبت می‌کند: اولی SDK جاوا است؛ دومی music bot کامل‌تری است که به‌دلیل تفاوت معماری و نسخه‌ها فقط الگوی قفل‌گذاری امنش به worker منتقل شد.

هیچ سرویس در این مخزن به ربات واقعی وصل یا اجرا نشده است. فایل‌های secret در Git قرار نمی‌گیرند.

## اجرای محلی

هر سرویس مستقل است؛ دستورها، نیازمندی‌ها و آزمون‌های هرکدام در README همان پوشه آمده‌اند. ابتدا `.env.example` هر سرویس را کپی و مقادیر محلی را تنظیم کنید. فایل `.env` را commit نکنید.

## Deploy روی Railway

در Railway یک project بسازید و دو service متصل به همین GitHub repository اضافه کنید. برای هر service، از **Settings → Source → Root Directory** مسیر مطلق همان پوشه را انتخاب کنید:

1. Bot service: `/bot`
2. Voice worker: `/worker`

هر سرویس Dockerfile خودش را دارد. طبق الگوی monorepo راهنمای Railway، این دو سرویس باید مستقل از پوشهٔ ریشه ساخته شوند. ابتدا متغیرهای لازم را در **Variables** همان سرویس تنظیم کنید، سپس deploy را دستی تأیید کنید. Worker نیازی به public domain ندارد؛ اگر URL خصوصی Railway برای دسترسی Bot استفاده می‌شود، مقدار `WORKER_BASE_URL` را روی سرویس Bot به نشانی private worker قرار دهید.

### متغیرهای Bot

`TELEGRAM_BOT_TOKEN` (لازم)، `OPENAI_API_KEY` (برای دستیار لازم)، `OPENAI_BASE_URL` و `OPENAI_MODEL` (اختیاری/قابل تنظیم)، `WORKER_BASE_URL` و `WORKER_API_TOKEN` (برای control تماس)، و `ADMIN_USER_IDS` (شناسه‌های عددی مدیران؛ اگر خالی باشد فرمان‌های هزینه‌زا/کنترلی fail-closed می‌شوند).

### متغیرهای Worker

`API_ID`, `API_HASH`, `TELEGRAM_SESSION_STRING` و `WORKER_API_TOKEN`. `TELEGRAM_SESSION_STRING` یک credential حساس برای حساب کاربری MTProto است؛ آن را در چت، Git، یا log قرار ندهید. فقط در Railway Variables/secret store خودتان تنظیم کنید. برای ساخت MTProto session، از فرایند امن و مورد اعتماد خودتان استفاده کنید؛ احراز هویت یا تماس واقعی در این پروژه انجام نشده است.

## GitHub، Railway و Slack

مخزن GitHub باید private بماند مگر اینکه مالک آن بعداً visibility را تغییر دهد. Railway را از داخل حساب خودتان به repo وصل کنید و دو service با root directoryهای بالا بسازید. اتصال Slack هنوز پیکربندی نشده؛ این نشست Slack connector را غیرفعال گزارش کرد و URL workspace در مرورگر sandbox بارگذاری نشد. برای Slack باید connector/workspace OAuth مجاز شود و روشن شود که هدف اعلان‌های deploy است یا دستورات/اعلان‌های اپ؛ تا آن زمان هیچ پیام یا bot به workspace ارسال نمی‌شود.

## آزمون و وضعیت

آزمون‌های هر سرویس محلی و بدون تماس live اجرا می‌شوند. پیکربندی secret، احراز هویت Telegram، اتصال Railway/Slack، و پخش واقعی در voice-chat مراحل جداگانهٔ deploy هستند و در این کد به‌عنوان انجام‌شده وانمود نشده‌اند.
