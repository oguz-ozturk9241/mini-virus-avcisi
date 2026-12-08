"""
MINI VIRÜS AVCISI
Örneklerden öğrenen, tek nöronlu gerçek bir yapay zekâ.

Bu program sadece hesap yapar:
- İnternete bağlanmaz.
- Bilgisayarındaki dosyalara ve programlara bakmaz, hiçbir şey yazmaz.
- Kullandığı "programlar" kendi ürettiği örnek sayılardır.
"""

import math
import random
import sys
import time

OZELLIKLER = ["dosya_degisim", "sifreleme", "gece_calisma", "bilinmeyen_baglanti", "imzali"]
GIZLI_KATSAYILAR = [2.0, 3.0, 0.5, 1.5, -2.5]   # Sadece öğretmen bilir, nörona verilmez.
GIZLI_ESIK = 2.0

ORNEK_SAYISI = 200
EGITIM_SAYISI = 160
TUR_SAYISI = 1000
OGRENME_HIZI = 0.1
GURULTU = 0.05                                  # Örneklerin %5'inin etiketi bilerek yanlış.


# 1. ADIM: Öğretmen örnek programları hazırlar
def veri_uret():
    veri = []
    for _ in range(ORNEK_SAYISI):
        x = [
            round(random.random(), 2),          # dosya_degisim: 0 ile 1 arası
            int(random.random() < 0.35),        # sifreleme
            int(random.random() < 0.40),        # gece_calisma
            int(random.random() < 0.40),        # bilinmeyen_baglanti
            int(random.random() < 0.50),        # imzali
        ]
        # Gizli kural: nöron bu satırı asla görmez, sadece sonucu (etiketi) görür.
        risk = sum(k * xi for k, xi in zip(GIZLI_KATSAYILAR, x))
        etiket = 1 if risk > GIZLI_ESIK else 0
        if random.random() < GURULTU:
            etiket = 1 - etiket                 # Gerçek hayat gibi biraz tutarsızlık
        veri.append((x, etiket))
    return veri


# 2. ADIM: Eğitim ve sınav diye ikiye ayır
def bol(veri):
    random.shuffle(veri)
    return veri[:EGITIM_SAYISI], veri[EGITIM_SAYISI:]


class Noron:
    # 3. ADIM: Boş beyin. Düğmeler rastgele başlar.
    def __init__(self):
        self.w = [random.uniform(-0.5, 0.5) for _ in range(5)]
        self.b = 0.0

    # 4. ADIM: Düşün. Çarp, topla, bük.
    def ileri(self, x):
        z = sum(w * xi for w, xi in zip(self.w, x)) + self.b
        z = max(-30, min(30, z))
        return 1 / (1 + math.exp(-z))

    # 6. ADIM: Düğmeleri azıcık düzelt. Bütün öğrenme bu üç satırda.
    def geri(self, x, hata):
        for i in range(5):
            self.w[i] -= OGRENME_HIZI * hata * x[i]
        self.b -= OGRENME_HIZI * hata


def olc(noron, veri):
    """Ortalama hata ve doğru bilinen örnek sayısı."""
    toplam_hata, dogru = 0.0, 0
    for x, etiket in veri:
        p = min(max(noron.ileri(x), 1e-9), 1 - 1e-9)
        toplam_hata += -(etiket * math.log(p) + (1 - etiket) * math.log(1 - p))
        dogru += int((p >= 0.5) == (etiket == 1))
    return toplam_hata / len(veri), dogru


# 7. ADIM: Öğrenmeyi ekrana yaz
def rapor(tur, noron, egitim):
    hata, dogru = olc(noron, egitim)
    dugmeler = " ".join(f"{w:6.2f}" for w in noron.w)
    print(f"{tur:5d}  {hata:5.3f}   %{100 * dogru / len(egitim):5.1f}  {dugmeler} {noron.b:6.2f}")


def egit(noron, egitim):
    print("\nEĞİTİM: düğmeler her turda azıcık değişiyor")
    print("  tur   hata  doğruluk  dosya  şifre   gece  bağl.   imza   eşik")
    print("-" * 66)
    rapor(0, noron, egitim)
    gosterilecek = {1, 5, 10, 25, 50} | set(range(100, TUR_SAYISI + 1, 100))
    for tur in range(1, TUR_SAYISI + 1):
        random.shuffle(egitim)
        for x, etiket in egitim:
            tahmin = noron.ileri(x)
            hata = tahmin - etiket              # 5. ADIM: Ne kadar yanıldın?
            noron.geri(x, hata)
        if tur in gosterilecek:
            rapor(tur, noron, egitim)
            if sys.stdout.isatty():
                time.sleep(0.15)


# 8. ADIM: Ahaa 1. Hiç görmediği programlar
def sinav(noron, test):
    _, dogru = olc(noron, test)
    print(f"\nAHAA 1 · SINAV: hiç görmediği {len(test)} programdan {dogru} tanesini doğru bildi "
          f"(%{100 * dogru / len(test):.0f})")


# 9. ADIM: Ahaa 2. Makine ne keşfetti?
def dugmeleri_goster(noron):
    print("\nAHAA 2 · KEŞİF: kimse söylemedi, nöron bunları kendisi buldu")
    print("(İkisi de en büyük değer 1 olacak şekilde ölçeklendi.)\n")
    print(f"{'özellik':<21}{'gizli kural':>12}{'nöron':>8}")
    en_buyuk_k = max(abs(k) for k in GIZLI_KATSAYILAR)
    en_buyuk_w = max(abs(w) for w in noron.w) or 1
    sira = sorted(range(5), key=lambda i: -abs(noron.w[i]))
    for i in sira:
        k, w = GIZLI_KATSAYILAR[i] / en_buyuk_k, noron.w[i] / en_buyuk_w
        cubuk = ("#" if w >= 0 else "-") * round(abs(w) * 20)
        print(f"{OZELLIKLER[i]:<21}{k:12.2f}{w:8.2f}  {cubuk}")
    print("\n# = şüpheyi artırıyor    - = şüpheyi azaltıyor")


def evet_mi(soru):
    while True:
        c = input(f"  {soru} (e/h): ").strip().lower()
        if c in ("q", "ç", "c"):
            raise KeyboardInterrupt
        if c in ("e", "h"):
            return int(c == "e")


# 10. ADIM: Ahaa 3. Sen bir program tarif et
def sor(noron):
    print("\nAHAA 3 · SIRA SENDE: bir program tarif et (çıkmak için q)")
    try:
        while True:
            print()
            while True:
                c = input("  Kaç dosyayı değiştiriyor? 0 (hiç) - 10 (yüzlerce): ").strip()
                if c.lower() == "q":
                    raise KeyboardInterrupt
                if c.isdigit() and 0 <= int(c) <= 10:
                    break
            x = [int(c) / 10,
                 evet_mi("Dosyaları şifreliyor mu?"),
                 evet_mi("Gece, kimse yokken mi çalışıyor?"),
                 evet_mi("Bilinmeyen bir adrese bağlanıyor mu?"),
                 evet_mi("Bilinen bir yayıncının imzası var mı?")]
            p = noron.ileri(x)
            etkiler = [noron.w[i] * x[i] for i in range(5)]
            en_etkili = max(range(5), key=lambda i: abs(etkiler[i]))
            karar = "ZARARLI" if p >= 0.5 else "TEMİZ"
            print(f"\n  KARAR: {karar} (zararlı olma ihtimali %{p * 100:.0f})")
            if etkiler[en_etkili] != 0:
                print(f"  Kararı en çok etkileyen: {OZELLIKLER[en_etkili]}")
    except (KeyboardInterrupt, EOFError):
        print("\nGörüşürüz.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("MINI VIRÜS AVCISI")
    egitim, test = bol(veri_uret())
    noron = Noron()
    egit(noron, egitim)
    sinav(noron, test)
    dugmeleri_goster(noron)
    if sys.stdin.isatty():
        sor(noron)


if __name__ == "__main__":
    main()
