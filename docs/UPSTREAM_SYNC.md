# همگام‌سازی با Upstream

- Origin: https://github.com/shahinesi/insights-persian.git
- شاخهٔ پیش‌فرض Origin: develop
- Upstream: https://github.com/frappe/insights.git
- شاخهٔ Upstream: develop
- شاخهٔ اتوماسیون: sync/upstream-develop

## عملکرد

Workflow تغییرات Upstream را دریافت و با شاخهٔ پیش‌فرض Origin ادغام می‌کند. نتیجه فقط روی شاخهٔ اختصاصی اتوماسیون push می‌شود و در Pull Request پیش‌نویس برای بازبینی قرار می‌گیرد. اگر تغییری برای پیشنهاد نباشد PR ساخته یا به‌روزرسانی نمی‌شود. در صورت conflict، اجرا متوقف و مسیر فایل‌های متعارض در گزارش Actions ثبت می‌شود. ادغام به شاخهٔ پیش‌فرض، تست، build، migration یا deployment خودکار انجام نمی‌شود.

مجوزها به contents: write و pull-requests: write محدود است و از GITHUB_TOKEN استفاده می‌شود.

## زمان‌بندی و اجرای دستی

بررسی روزانه ساعت 02:17 UTC (05:47 به وقت تهران) انجام می‌شود. برای اجرای دستی، در GitHub به Actions بروید، Workflow با نام Upstream sync proposal را انتخاب کنید و Run workflow را بزنید.

## بررسی Pull Request

Diff و commitها را بررسی کنید؛ فقط پس از تأیید خودتان PR را از GitHub ادغام کنید.

## رفع Merge Conflict

گزارش اجرای ناموفق Actions مسیرهای متعارض را نشان می‌دهد. روی شاخهٔ sync/upstream-develop conflictها را با حفظ تغییرات اختصاصی و upstream حل و push کنید، سپس Workflow را دستی اجرا کنید. اگر شاخهٔ اتوماسیون تاریخچهٔ جداشده یا وضعیت نامعتبر دارد، پیش از بازسازی آن تغییرات را بررسی کنید.

## غیرفعال‌سازی

از Settings → Actions → General → Disable actions برای کل مخزن استفاده کنید، یا ورودی schedule را از .github/workflows/upstream-sync.yml حذف و تغییر را از طریق PR ادغام کنید.

## محدودیت GITHUB_TOKEN

PRهایی که Workflow با GITHUB_TOKEN می‌سازد، رویداد pull_request را برای اجرای خودکار Workflowهای دیگر ایجاد نمی‌کنند. این Workflow نیز تست، build، migration یا deployment را dispatch نمی‌کند. برای اجرای CI پس از بررسی، آن را جداگانه و دستی از Actions اجرا کنید. PR upstream فقط پس از بررسی انسانی و با روش Merge Commit ادغام شود تا ارتباط تاریخچه با upstream حفظ شود.
