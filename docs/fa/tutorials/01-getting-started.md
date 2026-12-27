<div dir="rtl">

> **توجه:** ترجمهٔ این صفحه با هوش مصنوعی انجام شده است و ممکن است ایرادهای جزئی در ترجمه داشته باشد.

# ۱. شروع کار

[English version](../../tutorials/01-getting-started.md)

هدف: ساخت برنامه و محاسبهٔ گذردهی یک نانولولهٔ کربنی.

رایانهٔ لینوکسی ندارید؟ برنامه را در [Google Colab](06-google-colab.md) بسازید و سپس از بخش «نخستین شبیه‌سازی» همین صفحه ادامه دهید.

## ساخت برنامه

در Debian یا Ubuntu، این دستورها را در پوشهٔ اصلی مخزن اجرا کنید:

</div>

```bash
sudo apt-get install gcc make gfortran python3-dev python3-venv
python3 -m venv ~/vides-env
source ~/vides-env/bin/activate
pip install numpy matplotlib
./build.sh
export PYTHONPATH="$PWD/src:$PWD"
```

<div dir="rtl">

سطرهای دوم و سوم یک محیط پایتون جداگانه می‌سازند و وارد آن می‌شوند. با سطر آخر، پایتون ماژول را از هر پوشه‌ای پیدا می‌کند. در هر ترمینال تازه، سطرهای `source` و `export` را دوباره اجرا کنید. شبیه‌ساز فایل‌هایی مانند `Phi.ini` را در پوشهٔ محل اجرا می‌نویسد، پس بهتر است در پوشه‌ای جدا کار کنید:

</div>

```bash
mkdir -p ~/vides-work && cd ~/vides-work
```

<div dir="rtl">

## نخستین شبیه‌سازی

کد زیر را با نام `first.py` ذخیره و با `python3 first.py` اجرا کنید. اجرای آن چند ثانیه طول می‌کشد.

</div>

```python
from NanoTCAD_ViDES import *

CNT = nanotube(13, 2)          # a (13,0) zigzag tube, about 2 nm long
print("Band gap (eV):", CNT.gap())

CNT.charge_T()                 # solve the transport problem

plot(CNT.E, CNT.T)
xlabel("Energy (eV)")
ylabel("Transmission")
savefig("cnt_transmission.png")
```

<div dir="rtl">

شکاف نواری چاپ‌شده <span dir="ltr">0.753 eV</span> است و نمودار به این شکل درمی‌آید:

![گذردهی نانولولهٔ (13,0)](../../images/cnt_transmission.png)

## خواندن نمودار

- گذردهی در میانهٔ نمودار صفر است. اینجا شکاف نواری است و هیچ حالتی برای حمل جریان وجود ندارد.
- شکاف در نمودار <span dir="ltr">0.735 eV</span> است، یعنی کمی کمتر از <span dir="ltr">0.753 eV</span> چاپ‌شده. تابع <span dir="ltr">`gap()`</span> از فرمول سادهٔ <span dir="ltr">2 × 0.144 nm × 2.7 eV / diameter</span> استفاده می‌کند (diameter قطر نانولوله است) که برای نانولوله‌های پهن دقیق است. نمودار از محاسبهٔ کامل به دست می‌آید.
- در هر لبه، گذردهی به ۲ می‌رسد. ارتفاع هر پله تعداد مُدهای رسانش را نشان می‌دهد و نخستین زیرنوار نانولولهٔ زیگزاگ واگنی دوگانه دارد.
- منحنی نسبت به <span dir="ltr">0 eV</span> متقارن است، چون این مدل با الکترون و حفره یکسان رفتار می‌کند.
- وقتی ولتاژی اعمال نشده، طول نانولوله اثری ندارد: اتصال‌ها همان نانولوله را از دو طرف ادامه می‌دهند و در عمل با یک نانولولهٔ بی‌نقص و بی‌نهایت بلند سروکار داریم.
- <span dir="ltr">`gap()`</span> برای نانولوله‌های نیمه‌رساناست. نانولولهٔ <span dir="ltr">(12,0)</span> در این مدل فلزی است: گذردهی آن روی ۲ می‌ماند، هرچند <span dir="ltr">`gap()`</span> همچنان <span dir="ltr">0.816 eV</span> برمی‌گرداند.

صفحهٔ بعد: [۲. مفاهیم و قراردادها](02-concepts.md)

</div>
