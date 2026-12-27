<div dir="rtl">

> **توجه:** ترجمهٔ این صفحه با هوش مصنوعی انجام شده است و ممکن است ایرادهای جزئی در ترجمه داشته باشد.

# ۳. ترانزیستور نانولوله‌ای

[English version](../../tutorials/03-cnt-transistor.md)

هدف: شبیه‌سازی یک ترانزیستور دوگیتی و رسم مشخصهٔ انتقالی آن، یعنی جریان برحسب ولتاژ گیت.

این افزاره یک نانولولهٔ <span dir="ltr">(13,0)</span> به طول <span dir="ltr">15 nm</span> درون <span dir="ltr">SiO2</span> است. <span dir="ltr">5 nm</span> ابتدایی و <span dir="ltr">5 nm</span> انتهایی آن آلاییده‌اند و نقش سورس و درین را دارند. دو گیت، <span dir="ltr">5 nm</span> میانی را می‌پوشانند.

</div>

```
            z = 0        5            10        15 nm
   x = +2               [  top gate  ]
                 SiO2
   x =  0    [ source  |   channel    |  drain   ]   nanotube
                 SiO2
   x = -2               [ bottom gate ]
```

<div dir="rtl">

## اسکریپت

این کد نسخهٔ کوتاه‌شدهٔ [demo/tutorial_idvgs.py](../../../demo/tutorial_idvgs.py) با ولتاژهای کمتر و شرط توقف سخت‌گیرانه‌تر است. اجرای آن چند دقیقه طول می‌کشد و روی رایانه‌ای با هسته‌های کم بیشتر. مراحل آن به ترتیب چنین است: ۱) کانال، ۲) شبکه، ۳) گیت‌ها و اکسید، ۴) سرهم‌کردن اجزا و آلایش دو سر، ۵) جاروب ولتاژ گیت، ۶) رسم پتانسیل در طول نانولوله.

</div>

```python
from NanoTCAD_ViDES import *

# 1. The channel
CNT = nanotube(13, 15)
CNT.Nmodes = 2                 # keep two modes (used with modespace, below)
CNT.mu2 = -0.1                 # drain voltage of 0.1 V

# 2. The grid: position, spacing, position, spacing, ...
x = nonuniformgrid(array([-2, 0.3, 0, 0.2, 2, 0.3]))
grid = grid3D(x, x, CNT.z, CNT.x, CNT.y, CNT.z)

# 3. Gates and oxide: xmin, xmax, ymin, ymax, zmin, zmax
top = gate("hex", 2, 2, -2, 2, 5, 10)
bottom = gate("hex", -2, -2, -2, 2, 5, 10)
SiO2 = region("hex", -2, 2, -2, 2, grid.gridz[0], grid.gridz[-1])
SiO2.eps = 3.9

# 4. Put them together and dope the ends
p = interface3D(grid, top, bottom, SiO2)
p.modespace = "yes"
box = [grid.xmin, grid.xmax, grid.ymin, grid.ymax]
dope_reservoir(grid, p, CNT, 5e-3, array(box + [0, 5]))
dope_reservoir(grid, p, CNT, 5e-3, array(box + [10, 15]))

# 5. Sweep the gate voltage
voltages = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
currents = []
for i, Vg in enumerate(voltages):
    for g in (top, bottom):
        g.Ef = -Vg
        set_gate(p, g)
    if i == 0:
        solve_init(grid, p, CNT)      # a good first guess
    p.normpoisson = 1e-1
    p.normd = 1e-3                    # stop when the potential changes < 1 mV
    solve_self_consistent(grid, p, CNT)
    currents.append(CNT.current())

for Vg, I in zip(voltages, currents):
    print("RESULT Vg = %.1f V   I = %.2e A" % (Vg, I))

semilogy(voltages, currents, "o-")
xlabel("Gate voltage (V)")
ylabel("Drain current (A)")
tight_layout()
savefig("transfer.png")

# 6. The potential along the tube at the last voltage
figure()
plot(CNT.z, p.Phi[grid.swap], ".")
xlabel("Position along the tube (nm)")
ylabel("Potential (V)")
savefig("potential.png")
```

<div dir="rtl">

![مشخصهٔ انتقالی](../../images/cnt_transfer.png)

## به چه چیزهایی توجه کنیم

- &rlm;`grid.swap` شمارهٔ آن نقاط شبکه را نگه می‌دارد که محل اتم‌ها هستند؛ پس <span dir="ltr">`p.Phi[grid.swap]`</span> پتانسیل روی اتم‌هاست.
- محاسبهٔ هر ولتاژ از پاسخ ولتاژ قبلی شروع می‌شود و به تکرارهای کمتری نیاز دارد.
- ولتاژ مثبت گیت نوارها را در کانال پایین می‌کشد، سد میان سورس و درین را کوتاه‌تر می‌کند و جریان بیشتری عبور می‌دهد.
- کلیدزنی این افزاره ضعیف است: جریان در بازهٔ <span dir="ltr">0.5 V</span> فقط حدود ۲۰ برابر می‌شود. طول گیت تنها <span dir="ltr">5 nm</span> است؛ پس الکترون‌ها می‌توانند از سد تونل بزنند. در ولتاژ <span dir="ltr">0 V</span> تقریباً همهٔ جریان از تونل‌زنی است.
- دقت نتیجه را `p.normd` تعیین می‌کند. اسکریپت‌های نمونه مقدار <span dir="ltr">`5e-2`</span> را به کار می‌برند که سریع است، ولی حلقه را زود متوقف می‌کند و در اینجا جریان‌ها را <span dir="ltr">25–50%</span> کمتر از مقدار درست می‌دهد.
- گیت بلندتر کلیدزنی بسیار بهتری دارد. با نانولولهٔ <span dir="ltr">25 nm</span> و گیت <span dir="ltr">15 nm</span>، جریان از حدود <span dir="ltr">4e-12 A</span> در <span dir="ltr">0 V</span> به <span dir="ltr">2e-6 A</span> در <span dir="ltr">0.5 V</span> می‌رسد.

صفحهٔ بعد: [۴. نانونوارها و هامیلتونی دلخواه](04-ribbons-and-hamiltonians.md)

</div>
