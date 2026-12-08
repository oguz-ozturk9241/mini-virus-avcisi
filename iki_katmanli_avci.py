"""
İKİ KATMANLI VİRÜS AVCISI
Tek nöronun çözemediği bir kuralı, ikinci katmanla çözen küçük bir sinir ağı.

Bu program sadece hesap yapar:
- İnternete bağlanmaz.
- Bilgisayarındaki dosyalara ve programlara bakmaz, hiçbir şey yazmaz.
- Kullandığı "programlar" kendi ürettiği örnek sayılardır.
"""

import math
import random
import sys

OZELLIKLER = ["dosya_degisim", "sifreleme", "gece_calisma", "arka_plan", "imzali"]

ORNEK_SAYISI = 600
EGITIM_SAYISI = 480
GURULTU = 0.03          # Örneklerin %3'ünün etiketi bilerek yanlış.

ARA_NORON_SAYISI = 6    # 2. katmandaki nöron sayısı. Bunu değiştirip deneyebilirsin.
TUR_TEK = 200
TUR_IKI = 400
HIZ_TEK = 0.05
HIZ_IKI = 0.05


def gizli_kural(x):
    """Öğretmenin kuralı. Ağlar bu fonksiyonu görmez, sadece sonucunu görür."""
    dosya, sifre, gece, arka, imza = x
    if imza:
        return 0
    if sifre:
        return 1
    # Asıl zor kısım: "gece" tek başına ne iyi ne kötü. Anlamı programın türüne bağlı.
    # Arka planda + gece = yedekleme gibi, normal.
    # Ekranda + gündüz   = Word gibi, normal.
    # Diğer iki durumda çok dosya değiştirmek şüpheli.
    return int(dosya >= 0.5 and gece != arka)


def veri_uret():
    veri = []
    for _ in range(ORNEK_SAYISI):
        x = [round(random.random(), 2),
             int(random.random() < 0.20),
             int(random.random() < 0.50),
             int(random.random() < 0.50),
             int(random.random() < 0.30)]
        etiket = gizli_kural(x)
        if random.random() < GURULTU:
            etiket = 1 - etiket
        veri.append((x, etiket))
    random.shuffle(veri)
    return veri[:EGITIM_SAYISI], veri[EGITIM_SAYISI:]


def sigmoid(z):
    z = max(-30, min(30, z))
    return 1 / (1 + math.exp(-z))


class TekNoron:
    """İlk programdaki beyin: 5 düğme + 1 eşik."""

    def __init__(self):
        self.w = [random.uniform(-0.5, 0.5) for _ in range(5)]
        self.b = 0.0

    def ileri(self, x):
        return sigmoid(sum(w * xi for w, xi in zip(self.w, x)) + self.b)

    def ogren(self, x, etiket):
        hata = self.ileri(x) - etiket
        for i in range(5):
            self.w[i] -= HIZ_TEK * hata * x[i]
        self.b -= HIZ_TEK * hata


class IkiKatman:
    """
    Girdiler -> ARA KATMAN (kavramlar) -> çıkış nöronu (karar)
    """

    def __init__(self, ara_sayisi):
        self.n = ara_sayisi
        # Ara katman: her nöronun 5 girdi düğmesi ve 1 eşiği var.
        self.v = [[random.uniform(-1, 1) for _ in range(5)] for _ in range(self.n)]
        self.c = [random.uniform(-1, 1) for _ in range(self.n)]
        # Çıkış nöronu: her ara nöron için 1 düğme ve 1 eşik.
        self.u = [random.uniform(-1, 1) for _ in range(self.n)]
        self.b = 0.0

    def dugme_sayisi(self):
        return self.n * 6 + self.n + 1

    def ara(self, x):
        """1. adım: her ara nöron girdileri çarpar, toplar, büker (-1 ile +1 arası)."""
        return [math.tanh(sum(v * xi for v, xi in zip(self.v[j], x)) + self.c[j])
                for j in range(self.n)]

    def ileri(self, x):
        """2. adım: çıkış nöronu ara nöronların sonucuna aynı işlemi yapar."""
        h = self.ara(x)
        return sigmoid(sum(u * hj for u, hj in zip(self.u, h)) + self.b)

    def ogren(self, x, etiket):
        h = self.ara(x)
        p = sigmoid(sum(u * hj for u, hj in zip(self.u, h)) + self.b)
        hata = p - etiket
        for j in range(self.n):
            # GERİ YAYILIM: hata, çıkıştan ara katmana doğru geriye paylaştırılır.
            # Ara nöronun payı = hata x çıkıştaki düğmesi x o nöronun hassasiyeti
            pay = hata * self.u[j] * (1 - h[j] * h[j])
            for i in range(5):
                self.v[j][i] -= HIZ_IKI * pay * x[i]
            self.c[j] -= HIZ_IKI * pay
            self.u[j] -= HIZ_IKI * hata * h[j]
        self.b -= HIZ_IKI * hata


def olc(model, veri):
    toplam, dogru = 0.0, 0
    for x, etiket in veri:
        p = min(max(model.ileri(x), 1e-9), 1 - 1e-9)
        toplam += -(etiket * math.log(p) + (1 - etiket) * math.log(1 - p))
        dogru += int((p >= 0.5) == (etiket == 1))
    return toplam / len(veri), dogru


def egit(model, egitim, test, turlar, ad):
    print(f"\n{ad}")
    print("   tur    hata   eğitim   sınav")
    print("-" * 34)
    adim = max(1, turlar // 8)
    for tur in range(0, turlar + 1):
        if tur % adim == 0:
            h, d = olc(model, egitim)
            _, s = olc(model, test)
            print(f"{tur:6d}  {h:6.3f}   %{100 * d / len(egitim):5.1f}  %{100 * s / len(test):5.1f}")
        if tur < turlar:
            random.shuffle(egitim)
            for x, etiket in egitim:
                model.ogren(x, etiket)


DURUMLAR = [
    ("Word, gündüz ekranda", [0.9, 0, 0, 0, 0]),
    ("Yedekleme, gece arka planda", [0.9, 0, 1, 1, 0]),
    ("Gece ekranda toplu değişim", [0.9, 0, 1, 0, 0]),
    ("Gündüz arka planda toplu değişim", [0.9, 0, 0, 1, 0]),
]


def karsilastir(tek, iki):
    print("\nAHAA · AYNI 4 PROGRAM, İKİ BEYİN (zararlı olma ihtimali)\n")
    print(f"{'program':<34}{'doğrusu':>9}{'tek nöron':>12}{'iki katman':>12}")
    print("-" * 67)
    dogru_tek = dogru_iki = 0
    for ad, x in DURUMLAR:
        y = gizli_kural(x)
        pt, pi = tek.ileri(x), iki.ileri(x)
        ok_t, ok_i = (pt >= .5) == (y == 1), (pi >= .5) == (y == 1)
        dogru_tek += ok_t
        dogru_iki += ok_i
        print(f"{ad:<34}{'ZARARLI' if y else 'temiz':>9}"
              f"{f'%{pt * 100:.0f} ' + ('✓' if ok_t else '✗'):>12}"
              f"{f'%{pi * 100:.0f} ' + ('✓' if ok_i else '✗'):>12}")
    print(f"\nDoğru bilen: tek nöron {dogru_tek}/4, iki katman {dogru_iki}/4")


def kavramlari_goster(iki):
    print("\nARA KATMANIN İÇİ: her nöron bu programları görünce ne kadar yanıyor?")
    print("(+ yanıyor, - sönüyor. Bu kavramları ona kimse öğretmedi.)\n")
    baslik = "".join(f"{'N' + str(j + 1):>7}" for j in range(iki.n))
    print(f"{'program':<34}{baslik}")
    print("-" * (34 + 7 * iki.n))
    for ad, x in DURUMLAR:
        print(f"{ad:<34}" + "".join(f"{h:7.2f}" for h in iki.ara(x)))
    print(f"{'çıkıştaki düğmesi':<34}" + "".join(f"{u:7.2f}" for u in iki.u))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("İKİ KATMANLI VİRÜS AVCISI")
    egitim, test = veri_uret()

    tek = TekNoron()
    egit(tek, egitim, test, TUR_TEK, "1) TEK NÖRON · 6 düğme")

    iki = IkiKatman(ARA_NORON_SAYISI)
    egit(iki, egitim, test, TUR_IKI,
         f"2) İKİ KATMAN · {ARA_NORON_SAYISI} ara nöron + 1 çıkış · {iki.dugme_sayisi()} düğme")

    karsilastir(tek, iki)
    kavramlari_goster(iki)


if __name__ == "__main__":
    main()
