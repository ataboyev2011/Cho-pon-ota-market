

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from market.models import Category, Product


PRODUCTS = [
    ("Meva va sabzavotlar", "1000", "100", [
        "Kartoshka", "Piyoz", "Sabzi", "Pomidor", "Bodring",
        "Karam", "Gulkaram", "Baqlajon", "Qovoq", "Lavlagi",
        "Sarimsoq", "Bulgar qalampiri", "Achchiq qalampir",
        "Turp", "Sholg'om", "Olma", "Banan", "Apelsin",
        "Mandarin", "Limon"
    ]),
    ("Sut mahsulotlari", "5000", "500", [
        "Sut 1 litr", "Qatiq", "Kefir", "Smetana", "Tvorog",
        "Pishloq", "Qaymoq", "Yogurt", "Ryajenka", "Ayran",
        "Quyultirilgan sut", "Mozzarella", "Brinza", "Suzma",
        "Bolalar yogurti", "Shokoladli sut", "Vanilli yogurt",
        "Mevali yogurt", "Sariyog'", "Pishloqli tvorog"
    ]),
    ("Go'sht va parranda", "25000", "3000", [
        "Mol go'shti", "Qo'y go'shti", "Tovuq go'shti",
        "Tovuq soni", "Tovuq qanoti", "Tovuq filesi",
        "Mol qiymasi", "Qo'y qiymasi", "Jigar", "Yurak",
        "Kolbasa", "Sosiska", "Dudlangan kolbasa",
        "Mol qovurg'asi", "Qo'y qovurg'asi", "Tovuq ko'kragi",
        "Kurak go'shti", "Baliq", "Baliq filesi", "Tovuq oyoqchasi"
    ]),
    ("Ichimliklar", "3000", "1000", [
        "Coca-Cola", "Pepsi", "Fanta", "Sprite", "Fuse Tea",
        "Nestea", "Suv 0.5 litr", "Suv 1.5 litr",
        "Gazlangan suv", "Sharbat olma", "Sharbat apelsin",
        "Sharbat shaftoli", "Energetik ichimlik",
        "Muzli choy", "Limonad", "Kompot", "Mors",
        "Mineral suv", "Bolalar sharbati", "Moxito ichimligi"
    ]),
    ("Non va un mahsulotlari", "3000", "500", [
        "Oddiy non", "Patir non", "Kulcha non", "Baton",
        "Lavash noni", "Tandir non", "Bulochka", "Somsa",
        "Un 1 kg", "Un 2 kg", "Un 5 kg", "Makaron",
        "Spagetti", "Vermishel", "Lag'mon xamiri",
        "Chuchvara xamiri", "Pitsa xamiri", "Pechenye xamiri",
        "Qatlama", "Bublik"
    ]),
    ("Yorma va don mahsulotlari", "5000", "1000", [
        "Guruch", "Lazer guruch", "Devzira guruch", "Grechka",
        "Mosh", "Loviya", "No'xat", "Makkajo'xori yormasi",
        "Suli yormasi", "Arpa yormasi", "Manna yormasi",
        "Qizil yasmiq", "Yashil yasmiq", "Bug'doy",
        "Tariq", "Jo'xori", "Perlovka", "Oq loviya",
        "Qizil loviya", "Yorma aralashmasi"
    ]),
    ("Yog' va souslar", "8000", "1000", [
        "Kungaboqar yog'i", "Paxta yog'i", "Zaytun yog'i",
        "Sariyog'", "Mayonez", "Ketchup", "Tomat pastasi",
        "Xantal", "Soya sousi", "Sarimsoq sousi",
        "Barbekyu sousi", "Achchiq sous", "Salat sousi",
        "Sirka", "Olma sirkasi", "Margarin",
        "Pishirish yog'i", "Zaytun moyi", "Tartar sousi",
        "Pishloqli sous"
    ]),
    ("Shirinliklar", "2000", "1000", [
        "Shokolad", "Sutli shokolad", "Qora shokolad",
        "Oq shokolad", "Vafli", "Pechenye", "Keks",
        "Tort", "Marmelad", "Zefir", "Holva", "Konfet",
        "Karamel", "Lollipop", "Kruassan", "Donut",
        "Pranik", "Rulet", "Biskvit", "Chips shirin"
    ]),
    ("Gigiyena mahsulotlari", "5000", "1000", [
        "Shampun", "Bolalar shampuni", "Sovun", "Suyuq sovun",
        "Kir sovun", "Tish pastasi", "Tish cho'tkasi",
        "Og'iz chayish suyuqligi", "Dezodorant",
        "Soqol olish ko'pigi", "Soqol olish stanogi",
        "Hojatxona qog'ozi", "Salfetka", "Nam salfetka",
        "Paxta", "Paxta tayoqchalari", "Ayollar gigiyena vositasi",
        "Qo'l kremi", "Dush geli", "Soch konditsioneri"
    ]),
    ("Maishiy kimyo", "6000", "1500", [
        "Kir yuvish kukuni", "Suyuq kir yuvish vositasi",
        "Idish yuvish geli", "Idish yuvish gubkasi",
        "Oyna tozalagich", "Pol yuvish vositasi",
        "Hojatxona tozalagich", " Oqartirgich",
        "Kir sovun", "Dog' ketkazgich", "Yumshatgich",
        "Havo tozalagich", "Quvur tozalagich",
        "Mebel tozalagich", "Oshxona tozalagich",
        "Qo'lqop", "Axlat paketi", "Kir cho'tkasi",
        "Kir yuvish kapsulasi", "Soda"
    ]),
    ("Kosmetika", "7000", "2000", [
        "Yuz kremi", "Qo'l kremi", "Lab bo'yog'i",
        "Tonal krem", "Tush", "Ko'z qalami", "Atir",
        "Bolalar kremi", "Quyoshdan himoya kremi",
        "Makiyaj tozalagich", "Yuz niqobi", "Lab balzami",
        "Soch spreyi", "Soch geli", "Tirnoq laki",
        "Atir sovuni", "Yuz yuvish geli", "Pudra",
        "Ko'z soyasi", "Kosmetik paxta"
    ]),
    ("Konserva mahsulotlari", "7000", "1500", [
        "Yashil no'xat konservasi", "Makkajo'xori konservasi",
        "Bodring konservasi", "Pomidor konservasi",
        "Zaytun konservasi", "Qo'ziqorin konservasi",
        "Baliq konservasi", "Tuna konservasi",
        "Go'sht konservasi", "Loviya konservasi",
        "Tomat sousi", "Adjika", "Murabbo",
        "Asal", "Qulupnay murabbosi", "Shaftoli konservasi",
        "Ananas konservasi", "Olcha murabbosi",
        "Baqlajon ikrasi", "Tuzlangan karam"
    ]),
    ("Muzlatilgan mahsulotlar", "10000", "2000", [
        "Chuchvara", "Manti", "Pelmen", "Muzqaymoq",
        "Muzlatilgan baliq", "Muzlatilgan tovuq",
        "Muzlatilgan kartoshka", "Muzlatilgan qulupnay",
        "Muzlatilgan gilos", "Muzlatilgan sabzavot",
        "Muzlatilgan brokkoli", "Muzlatilgan makkajo'xori",
        "Nuggets", "Kotlet", "Blinchik",
        "Muzlatilgan xamir", "Muzlatilgan somsa",
        "Muzlatilgan kotlet", "Qisqichbaqa tayoqchasi",
        "Muzlatilgan ko'kat"
    ]),
    ("Uy-ro'zg'or buyumlari", "3000", "1500", [
        "Oshxona sochiq", "Stakan", "Piyola", "Likopcha",
        "Qoshiq", "Sanchqi", "Pichoq", "Choynak",
        "Termos", "Plastik idish", "Chelak", "Supurgi",
        "Pol artgich", "Gubka", "Oshxona taxtachasi",
        "Oziq-ovqat paketi", "Folga", "Oziq-ovqat plyonkasi",
        "Gugurt", "Sham"
    ]),
    ("Bolalar mahsulotlari", "5000", "1000", [
        "Bolalar pampersi", "Bolalar salfetkasi",
        "Bolalar sovuni", "Bolalar shampuni",
        "Bolalar kremi", "Bolalar pyuresi",
        "Bolalar bo'tqasi", "Bolalar sharbati",
        "Bolalar pechenyesi", "Bolalar suti",
        "Bolalar tish pastasi", "Bolalar tish cho'tkasi",
        "Bolalar vannasi geli", "Bolalar yog'i",
        "Bolalar kiyim sovuni", "Bolalar tagligi",
        "Bolalar butilkasi", "Bolalar so'rg'ichi",
        "Bolalar idishi", "Bolalar ozuqasi"
    ]),
]


class Command(BaseCommand):
    help = "CHO‘PON OTA MARKET uchun 300 ta mahsulot qo‘shish"

    @transaction.atomic
    def handle(self, *args, **options):
        added = 0

        for category_name, base_price, step, names in PRODUCTS:
            category, created = Category.objects.get_or_create(
                name=category_name
            )

            for index, name in enumerate(names):
                price = (
                    Decimal(base_price)
                    + Decimal(step) * index
                )

                product, created = Product.objects.get_or_create(
                    category=category,
                    name=name,
                    defaults={
                        "price": price,
                        "available": True,
                        "description": f"{name} - sifatli mahsulot."
                    }
                )

                if created:
                    added += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Muvaffaqiyatli! {added} ta yangi mahsulot qo‘shildi."
            )
        )
