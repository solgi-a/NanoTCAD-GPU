<div dir="rtl">

> **توجه:** ترجمهٔ این صفحه با هوش مصنوعی انجام شده است و ممکن است ایرادهای جزئی در ترجمه داشته باشد.

# ۴. نانونوارها و هامیلتونی دلخواه

[English version](../../tutorials/04-ribbons-and-hamiltonians.md)

هدف: کار با نانونوار گرافنی و سپس تعریف ماده‌ای به انتخاب خودتان.

## نانونوار گرافنی

</div>

```python
from NanoTCAD_ViDES import *

GNR = nanoribbon(6, 5)         # 12 atomic rows, 1.37 nm wide, 4.9 nm long
GNR.Elower = -2
GNR.Eupper = 2
GNR.dE = 0.01
GNR.charge_T()

print("Band gap (eV):", GNR.gap())
plot(GNR.E, GNR.T)
xlabel("Energy (eV)")
ylabel("Transmission")
savefig("gnr_transmission.png")
```

<div dir="rtl">

آرگومان اول نصف تعداد ردیف‌های اتمی در پهنای نانونوار است. برای ساخت ترانزیستور، در آموزش ۳ به‌جای `nanotube` بنویسید `nanoribbon`، سطرهای مربوط به فضای مُد (`Nmodes` و `modespace`) را حذف کنید و شبکه، گیت‌ها و اکسید را در راستای `y` آن‌قدر پهن بگیرید که نانونوار، که بین 0 و <span dir="ltr">1.37 nm</span> قرار دارد، در آن‌ها جا شود. نمونهٔ کامل در [demo/tutorial_selfconsistentGNRschottky.py](../../../demo/tutorial_selfconsistentGNRschottky.py) آمده است. این نمونه اتصال فلزی (شاتکی) هم دارد: <span dir="ltr">`GNR.contact = "Schottky"`</span>.

## هامیلتونی دلخواه

<span dir="ltr">`Hamiltonian(n, Nc)`</span> هر مدل بستگی قوی را می‌پذیرد که از `Nc` برش و در هر برش از `n` اتم ساخته شده باشد. شما جدولی به نام `H` را پر می‌کنید:

- سطر اول تعداد اوربیتال‌های هر اتم است و پس از آن صفر می‌آید.
- هر سطر دیگر به شکل <span dir="ltr">`[i, j, value]`</span> است. اگر <span dir="ltr">`i == j`</span> باشد، مقدار آن انرژی جایگاه (on-site) است؛ وگرنه جفت‌شدگی میان اتم‌های `i` و `j` است. شماره‌گذاری اتم‌ها از ۱ و برش به برش است و هر جفت فقط یک بار، با <span dir="ltr">`i < j`</span>، نوشته می‌شود.
- اگر هر اتم <span dir="ltr">*m*</span> اوربیتال داشته باشد، `value` به بلوکی <span dir="ltr">m × m</span> تبدیل می‌شود که با <span dir="ltr">m²</span> عدد نوشته می‌شود.

ساده‌ترین حالت، زنجیره‌ای از تک‌اتم‌ها با جفت‌شدگی <span dir="ltr">*t*</span> است. پاسخ دقیق آن معلوم است: گذردهی برای <span dir="ltr">\|E\| < 2\|t\|</span> برابر ۱ و بیرون از این بازه صفر است.

</div>

```python
from NanoTCAD_ViDES import *

Nc = 12                        # atoms in the chain
t = -1.0                       # coupling (eV)

rows = [[1, 0, 0]]                                 # one orbital per atom
rows += [[i, i, 0.0] for i in range(1, Nc + 1)]    # on-site energies
rows += [[i, i + 1, t] for i in range(1, Nc)]      # couplings

chain = Hamiltonian(1, Nc)
chain.H = array(rows, dtype=complex)
chain.Elower = -3
chain.Eupper = 3
chain.dE = 0.05
chain.eta = 1e-5
chain.charge_T()

n = int(round((chain.Eupper - chain.Elower) / chain.dE))
E, T = chain.E[:n], chain.T[:n]
print("RESULT inside the band: ", T[abs(E) < 1.9].min(), T[abs(E) < 1.9].max())
print("RESULT outside the band:", T[abs(E) > 2.1].max())
```

<div dir="rtl">

اتصال‌ها خودکار ساخته می‌شوند: چهار برش اول تا بی‌نهایت در سمت چپ و چهار برش آخر تا بی‌نهایت در سمت راست تکرار می‌شوند. پس این برش‌ها باید شبیه مادهٔ اتصال باشند. دست‌کم ۸ برش به کار ببرید؛ با ۴ برش یا کمتر، برنامه از کار می‌افتد.

نمونه‌ای بزرگ‌تر، یعنی نانونواری که به شکل هامیلتونی نوشته شده، در [demo/tutorial_Hamilton.py](../../../demo/tutorial_Hamilton.py) آمده است.

صفحهٔ بعد: [۵. مواد دوبعدی](05-2d-materials.md)

</div>
