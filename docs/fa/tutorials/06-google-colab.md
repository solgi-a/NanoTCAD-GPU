<div dir="rtl">

> **توجه:** ترجمهٔ این صفحه با هوش مصنوعی انجام شده است و ممکن است ایرادهای جزئی در ترجمه داشته باشد.

# ۶. اجرا در Google Colab

هدف: ساخت و اجرای شبیه‌ساز در مرورگر، بدون نصب هیچ برنامه‌ای روی رایانهٔ خودتان. فقط به یک حساب گوگل نیاز دارید.

Google Colab یک دفترچه (notebook) در اختیارتان می‌گذارد که به یک رایانهٔ لینوکسی موقت وصل است. این آموزش جای مرحلهٔ ساخت برنامه در [آموزش ۱](01-getting-started.md) را می‌گیرد و پس از آن می‌توانید همهٔ آموزش‌های دیگر را همان‌جا انجام دهید.

## مرحلهٔ ۱. انتخاب سخت‌افزار

در [سایت Colab](https://colab.research.google.com/) یک دفترچهٔ خالی بسازید. کد هر مرحله را در یک سلول تازه بگذارید و با <span dir="ltr">Shift+Enter</span> اجرا کنید.

ماشین معمولی (CPU) برای همهٔ آموزش‌ها کافی است. اگر می‌خواهید GPU را امتحان کنید، پیش از شروع گزینهٔ <span dir="ltr">**Runtime > Change runtime type > T4 GPU**</span> را انتخاب کنید. اگر بعداً آن را عوض کنید، ماشینی تازه و خالی می‌گیرید و باید برنامه را دوباره بسازید.

## مرحلهٔ ۲. دریافت و ساخت برنامه

این کار یکی دو دقیقه طول می‌کشد.

</div>

```python
%cd /content
!apt-get -qq install -y gfortran > /dev/null
!git clone -q https://github.com/solgi-a/NANO-TCAD-VIDES-GPU.git
%cd /content/NANO-TCAD-VIDES-GPU
!./build.sh $(nvcc --version > /dev/null 2>&1 && nvidia-smi > /dev/null 2>&1 && echo --gpu) > build.log 2>&1
!tail -n 2 build.log
```

<div dir="rtl">

بخش داخل <span dir="ltr">`$( )`</span> اگر ماشین GPU داشته باشد، گزینهٔ <span dir="ltr">`--gpu`</span> را اضافه می‌کند. اگر ساخت موفق باشد، خروجی شامل <span dir="ltr">`Built src/NanoTCAD_ViDESmod.so`</span> است. وگرنه نخستین خطا را در `build.log` پیدا کنید.

در دفترچه، علامت <span dir="ltr">`!`</span> یک دستور لینوکس را اجرا می‌کند و <span dir="ltr">`%cd`</span> پوشه را عوض می‌کند.

## مرحلهٔ ۳. معرفی محل کد به پایتون

</div>

```python
import os, sys

ROOT = "/content/NANO-TCAD-VIDES-GPU"
sys.path[:0] = [ROOT + "/src", ROOT]                  # for this notebook
os.environ["PYTHONPATH"] = ROOT + "/src:" + ROOT      # for scripts run with !

os.makedirs("/content/work", exist_ok=True)
%cd /content/work
```

<div dir="rtl">

این سلول جای سطر `export PYTHONPATH` در آموزش ۱ را می‌گیرد. نتایج شما در <span dir="ltr">`/content/work`</span> ذخیره می‌شوند.

## مرحلهٔ ۴. نخستین شبیه‌سازی

</div>

```python
from NanoTCAD_ViDES import *

CNT = nanotube(13, 2)
CNT.charge_T()

plot(CNT.E, CNT.T)
xlabel("Energy (eV)")
ylabel("Transmission")
show()
```

<div dir="rtl">

حل‌کننده گزارشی چاپ می‌کند و نمودار زیر آن ظاهر می‌شود. نمودار باید شبیه نمودار [آموزش ۱](01-getting-started.md) باشد.

## مرحلهٔ ۵. شبیه‌سازی‌های طولانی‌تر: اجرای اسکریپت

شبیه‌سازی ترانزیستور هزاران سطر چاپ می‌کند. بهتر است برنامه را در یک فایل ذخیره و به‌صورت اسکریپت اجرا کنید و گزارش آن را به فایل دیگری بفرستید. در سطر اول سلول <span dir="ltr">`%%writefile`</span> را بنویسید و برنامه را زیر آن بگذارید:

</div>

```python
%%writefile ribbon.py
from NanoTCAD_ViDES import *

GNR = nanoribbon(6, 5)
GNR.Elower = -2
GNR.Eupper = 2
GNR.dE = 0.01
GNR.charge_T()
print("RESULT gap (eV):", GNR.gap())

plot(GNR.E, GNR.T)
xlabel("Energy (eV)")
ylabel("Transmission")
savefig("ribbon.png")
```

<div dir="rtl">

سپس آن را در سلول بعدی اجرا کنید و نتیجه و تصویر را ببینید:

</div>

```python
!MPLBACKEND=Agg python3 ribbon.py > ribbon.log 2>&1
!grep RESULT ribbon.log

from IPython.display import Image
Image("ribbon.png")
```

<div dir="rtl">

عبارت <span dir="ltr">`MPLBACKEND=Agg`</span> به اسکریپت می‌گوید نمودارها را در فایل رسم کند، چون پنجره‌ای در کار نیست. اگر نتیجه‌ای ظاهر نشد، انتهای `ribbon.log` را بخوانید.

با ترانزیستور [آموزش ۳](03-cnt-transistor.md) هم همین کار را بکنید: اسکریپت آن از پیش سطرهایی چاپ می‌کند که با `RESULT` شروع می‌شوند و نمودارهایش را ذخیره می‌کند.

## مرحلهٔ ۶. بررسی GPU

روی ماشین دارای GPU، هر حل سخت‌افزار به‌کاررفته را چاپ می‌کند:

</div>

```python
!grep "NEGF backend" ribbon.log
```

<div dir="rtl">

این سطر نام GPU را نشان می‌دهد، مثلاً Tesla T4. اگر نوشته بود <span dir="ltr">`CPU only (built without GPU=1)`</span>، مرحلهٔ ۲ را دوباره اجرا کنید و `build.log` را ببینید. اگر نوشته بود `no CUDA device found`، ماشین GPU ندارد: به مرحلهٔ ۱ برگردید.

برای مقایسهٔ این دو، این نانولولهٔ بزرگ‌تر را به‌صورت اسکریپت ذخیره کنید:

</div>

```python
%%writefile speed.py
import time
from NanoTCAD_ViDES import *

CNT = nanotube(19, 10)
CNT.Elower = -1.5
CNT.Eupper = 1.5
CNT.dE = 0.005
for run in (1, 2):             # the first run includes starting the GPU
    start = time.time()
    CNT.charge_T()
    print("RESULT run", run, "took %.2f s" % (time.time() - start))
```

<div dir="rtl">

</div>

```python
!echo "default:";  python3 speed.py | grep RESULT
!echo "CPU only:"; VIDES_GPU=0 python3 speed.py | grep RESULT
```

<div dir="rtl">

اجراهای دوم را با هم مقایسه کنید. مسئله‌های کوچک ممکن است روی GPU کندتر باشند؛ [مرجع کامل](../full-reference.md#gpu-limits) علت را توضیح می‌دهد.

## مرحلهٔ ۷. ذخیرهٔ کار

وقتی اتصال را قطع کنید یا مدتی کاری نکنید، ماشین و همهٔ فایل‌های آن پاک می‌شوند. برای دریافت یک فایل:

</div>

```python
from google.colab import files
files.download("ribbon.png")
```

<div dir="rtl">

یا کل پوشه را در Google Drive خود کپی کنید. Colab ابتدا از شما اجازه می‌گیرد:

</div>

```python
from google.colab import drive
drive.mount("/content/drive")
!cp -r /content/work /content/drive/MyDrive/vides-work
```

<div dir="rtl">

خودِ دفترچه وقتی در Drive شما ذخیره می‌شود که <span dir="ltr">**File > Save a copy in Drive**</span> را انتخاب کنید.

## خوب است بدانید

| چه پیش می‌آید | علت و راه‌حل |
|---|---|
| پیام «<span dir="ltr">Your session crashed</span>» | برخی اشتباه‌ها در ورودی، حل‌کننده و همراه آن کل دفترچه را متوقف می‌کنند. مرحله‌های ۳ و ۴ را دوباره اجرا کنید و برنامه‌های تازه را به‌صورت اسکریپت (مرحلهٔ ۵) اجرا کنید که دفترچه را از کار نمی‌اندازد. |
| `No module named NanoTCAD_ViDESmod` | ساخت برنامه ناموفق بوده، یا مرحلهٔ ۳ از زمان شروع نشست اجرا نشده است. |
| برنامه را دوباره ساختید ولی چیزی عوض نشد | پایتون ماژول قدیمی را نگه می‌دارد. <span dir="ltr">**Runtime > Restart session**</span> را انتخاب کنید و مرحلهٔ ۳ را دوباره اجرا کنید. |
| `sum`، `any` یا `all` رفتار عجیبی دارند | دستور <span dir="ltr">`from NanoTCAD_ViDES import *`</span> نسخه‌های NumPy را جای آن‌ها می‌گذارد. نام‌های کوتاهی مانند `q` را هم تعریف می‌کند؛ پس از این نام‌ها دوباره استفاده نکنید. |
| GPU در دسترس نیست | GPU رایگان محدود است و همیشه پیدا نمی‌شود. همهٔ آموزش‌ها روی CPU هم اجرا می‌شوند. |
| اجرا از لپ‌تاپ شما کندتر است | ماشین‌های رایگان هسته‌های CPU کمی دارند. |
| نشست در میانهٔ یک اجرای طولانی تمام می‌شود | نشست‌های رایگان محدودند و حداکثر ۱۲ ساعت طول می‌کشند. نتایج را در طول کار ذخیره کنید. [پرسش‌های متداول Colab](https://research.google.com/colaboratory/faq.html) را ببینید. |

برای اجرای اسکریپت‌های پوشهٔ <span dir="ltr">`demo/`</span> ابتدا به آن پوشه بروید:

</div>

```python
%cd /content/NANO-TCAD-VIDES-GPU/demo
!MPLBACKEND=Agg python3 tutorial_GNR.py | tail -n 5
%cd /content/work
```

<div dir="rtl">

[جدول اسکریپت‌های نمونه](README.md#demos) نیازهای هرکدام را نشان می‌دهد.

بازگشت به [فهرست آموزش‌ها](README.md)

</div>
