<div dir="rtl">

> **توجه:** ترجمهٔ این صفحه با هوش مصنوعی انجام شده است و ممکن است ایرادهای جزئی در ترجمه داشته باشد.

# ۵. مواد دوبعدی

[English version](../../tutorials/05-2d-materials.md)

هدف: شبیه‌سازی ورقه‌ای که در یک راستا بسیار پهن است.

ساختار یک ورقهٔ پهن در راستای پهنا تکرار می‌شود. بنابراین برنامه یک نوار باریک را برای تعداد زیادی بردار موج عرضی <span dir="ltr">*k*</span> حل و نتیجه‌ها را جمع می‌کند. این کار دو تفاوت ایجاد می‌کند:

- بازه و گام <span dir="ltr">*k*</span> را شما تعیین می‌کنید: `kmin`، `kmax` و `dk`.
- گذردهی به ازای هر متر پهناست و جریان برحسب <span dir="ltr">A/m</span>.

## گرافن

</div>

```python
from NanoTCAD_ViDES import *

FLAKE = graphene(5)            # 5 nm long
kF = 2 * pi / (3 * sqrt(3) * FLAKE.acc)            # where the bands touch
FLAKE.dk = 0.02
FLAKE.kmin = kF - 1
FLAKE.kmax = kF + 1
FLAKE.Elower = -0.5
FLAKE.Eupper = 0.5
FLAKE.dE = 0.02
FLAKE.charge_T()

n = int(round((FLAKE.Eupper - FLAKE.Elower) / FLAKE.dE))
plot(FLAKE.E[:n], FLAKE.T[:n])
xlabel("Energy (eV)")
ylabel("Transmission per metre")
savefig("graphene_transmission.png")
print("RESULT", FLAKE.E[n - 5], FLAKE.T[n - 5])
```

<div dir="rtl">

گرافن شکاف ندارد؛ پس گذردهی به‌جای یک ناحیهٔ تختِ صفر، به شکل حرف «V» درمی‌آید. شکستگی‌های کوچک منحنی از محدود بودن گام `dk` است. منحنی با مقدار نظری بر واحد پهنا، <span dir="ltr">T = 2\|E\| / (πħv)</span> با <span dir="ltr">ħv = 1.5 × 0.144 nm × 2.7 eV</span>، همخوان است.

## ترانزیستورهای TMD

فایل [module_TMD.py](../../../module_TMD.py) یک دی‌کالکوژنید فلز واسطه با شکاف <span dir="ltr">1.78 eV</span> را توصیف می‌کند. ترانزیستور کامل در [demo/tutorial_TMD.py](../../../demo/tutorial_TMD.py) همان مراحل آموزش ۳ را دنبال می‌کند، با این تفاوت‌ها:

| نانولوله | ورقهٔ دوبعدی |
|---|---|
| `grid3D`، `interface3D` | `grid2D`، `interface2D` |
| جعبه‌ها در x، y و z مرز دارند | جعبه‌ها در x و y مرز دارند |
| ترابرد در راستای z | ترابرد در راستای y |

جاروب روی ولتاژ، <span dir="ltr">*k*</span> و انرژی به تعداد زیادی حل می‌انجامد، پس اجرای این اسکریپت‌ها طولانی است. با یک یا دو ولتاژ و `dk` درشت شروع کنید. GPU هم در همین موارد به کار می‌آید: [مرجع کامل](../full-reference.md#gpu) را ببینید.

صفحهٔ بعد: [۶. اجرا در Google Colab](06-google-colab.md)، یا بازگشت به [فهرست آموزش‌ها](README.md)

</div>
