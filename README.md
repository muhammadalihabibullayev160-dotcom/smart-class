# SmartClass Pro 0.1

Windows 10/11 uchun sinf boshqaruvi prototipi. Python 3.10+ talab etiladi. Internet talab qilinmaydi.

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

GitHub Actions orqali SmartClass-Pro-Setup.exe nomli bitta o‘rnatuvchi yig‘iladi. O‘rnatish vaqtida Admin (o‘qituvchi) yoki User (o‘quvchi) rejimini tanlang. Ish stolidagi SmartClass Pro yorlig‘i tanlangan rejimni ishga tushiradi. Admin rejimida sinf paroli yaratiladi, User rejimida o‘qituvchi bergan tasdiqlangan HTTPS sinf manzili ochiladi. Python alohida o‘rnatilmaydi. Admin rejimi Windows administrator huquqlarini talab qilmaydi.
