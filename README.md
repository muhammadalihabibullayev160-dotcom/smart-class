# SmartClass Pro 1.2

Windows 10/11 uchun sinf boshqaruvi prototipi. Manba kodini ishga tushirish uchun Python 3.10+ talab etiladi. Internet talab qilinmaydi.

## Arxitektura

O‘qituvchi kompyuterida Python HTTP(S) server ishlaydi. Brauzer interfeysi o‘qituvchi va o‘quvchi rollariga ega. O‘quvchi ulanish kodi bilan so‘rov yuboradi, o‘qituvchi uni tasdiqlaydi. Server guruh, topshiriq, xabar va havolalarni JSON faylga saqlaydi. Sessiya tokenlari tasodifiy va xotirada saqlanadi.

## Mahalliy sinov

1. Python 3 o‘rnating. O‘qituvchi kompyuterida `py -3 server.py` buyrug‘ini ishga tushiring.
2. 12 yoki undan ko‘p belgili maxfiy parol kiriting. Brauzerda http://127.0.0.1:8765 manzilini oching.
3. O‘qituvchi rejimida parol bilan kiring. Boshqa brauzer profilida shu manzilni ochib o‘quvchi rejimini tanlang va kodni kiriting.
4. O‘quvchini tasdiqlang, guruh yarating va xabar yuboring. Ulanish holati har 4 soniyada yangilanadi.
5. Sinov tugagach server oynasida Ctrl+C bosing.

## Maktab LAN tarmog‘i

Maktab IT administratori tasdiqlagan, IP manzilga mos va qurilmalar ishonadigan TLS sertifikati va kaliti zarur. Masalan, administrator bergan IP va sertifikat yo‘llarini ishlatib `py -3 server.py --host 192.168.1.10 --cert classroom.pem --key classroom-key.pem` ni ishga tushiring. O‘quvchilar brauzerida tasdiqlangan HTTPS manzilni ochadi. Firewall qoidalari va sertifikatlar IT administratori tomonidan sozlanadi.

## Holat

Bu boshlang‘ich prototip. Xabar, topshiriq va havola yuborish, guruhlar, qo‘lda ulanish tasdig‘i, rollar, tarix, uch til va mavzular ishlaydi. 10 KB gacha TXT matn fayli yuborish sinov rejimida mavjud. Boshqa fayl turlari, ekran almashish, Windows boshqaruv integratsiyasi hali tayyor emas. Windows qurilmalarida mahsulotning to‘liq sinovi va xavfsizlik tekshiruvi kerak.

## Windows EXE

GitHub Actions orqali SmartClass-Pro-Setup.exe nomli bitta o‘rnatuvchi yig‘iladi. O‘rnatishda Admin (o‘qituvchi) yoki User (o‘quvchi) rejimini tanlang. Yorliq tanlangan rejimning alohida Windows oynasini ochadi. Brauzer hamda Python o‘rnatish kerak emas.

Admin oynasida yangi sinf paroli, ulanish kodi, o‘quvchilar, tasdiqlash, guruhlar, xabarlar va tarix mavjud. User oynasida tasdiqlangan sinf manzili, ism, kod va kelgan topshiriqlar aks etadi. Mahalliy sinov odatda 127.0.0.1:8765 orqali ishlaydi. Maktab LAN sozlamasi uchun IT administratori tasdiqlagan sertifikat va manzil bilan avvalgi server parametrlarini Admin yorlig‘iga qo‘shishi mumkin. Windows o‘rnatuvchi va grafik interfeysning Windowsdagi sinovi hali tasdiqlanmagan.

## Boshqaruv paneli

Neon moviy va binafsha aksentli qorong‘i yon menyu, ulanish statistikasi, tanlangan o‘quvchi ma’lumoti, o‘quvchi kartalari, qidiruv, holat filtrlari, xabar, topshiriq, TXT, havola, guruh va tarix tugmalari. Kartalar real ulanish holatidan foydalanadi. Kompyuter ekranlari o‘rnida ulanish holati ko‘rsatiladi.

Neon Edition: ikki qatlamli konturlar, rangli statistika, klaviatura bilan ishlaydigan yorqin harakat tugmalari va yaxshilangan bo‘sh sinf ko‘rinishi.

Versiya 0.7: yumaloq moviy panellar, och rangli o‘quvchilar bo‘limi va sakkiz ustunli kartalar.

Versiya 0.8: yorqin neon kontur va PDF, PNG, JPG, TXT dars materiallari (1 MB gacha). O‘quvchi kelgan faylni o‘zi tanlab saqlaydi.

Versiya 0.9: Admin taklif havolasini nusxalab o‘quvchiga beradi. User havola va ismini kiritadi; alohida kod maydoni olib tashlangan. Havoladagi sessiya kodi autentifikatsiya va o‘qituvchi tasdig‘ini saqlaydi. Havolani faqat sinf ishtirokchilariga bering.

Versiya 1.0: mahalliy Admin dasturi yangi sessiya uchun tasodifiy maxfiy kalit yaratadi; qo‘lda parol kiritish talab qilinmaydi. Admin sessiyasi autentifikatsiyadan o‘tadi. Barcha tasdiqlangan o‘quvchilarga fayl yuborish tugmasi mavjud.

Versiya 1.1: o‘quvchi darsdan chiqish so‘rovini yuboradi va o‘qituvchi javobini ko‘radi. Dastur oynasini odatdagi Windows tugmasi bilan erkin yopish mumkin.

## Versiya 1.2

Hisobot oynasidan joriy darsdagi o‘quvchilar, guruhlar, ulanish holati va chiqish so‘rovlari CSV faylga saqlanadi.

## O‘rganilgan ochiq kodli loyihalar

- [Chamilo](https://github.com/chamilo/chamilo-lms) — davomat, topshiriqlar, guruhlar va hisobotlar.
- [LAMS](https://github.com/lamsfoundation/lams) — individual va guruhli dars faoliyatlari.
- [GradeBook](https://github.com/daulric-dev/gb) — davomat, topshiriqlar va o‘quvchi portali.

SmartClass CSV hisoboti mustaqil yozilgan, boshqa loyihalardan manba kodi ko‘chirilmagan.
