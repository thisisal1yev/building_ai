import streamlit as st
from streamlit_drawable_canvas import st_canvas
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from io import BytesIO
import math
import asyncio
import sys

# Windows uchun event loop policy sozlash
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

if "page" not in st.session_state:
    st.session_state.page = "home"

# ============================================================================
# QURILISH KALKULYATORI KLASSI - MUHANDISLIK HISOBLARI
# ============================================================================

class QurilishKalkulyatori:
    """
    Muhandislik formulalariga asoslangan qurilish xarajatlari kalkulyatori.
    Barcha hisoblash qurilish standartlariga muvofiq amalga oshiriladi.
    """

    def __init__(self, kenglik, uzunlik, qavatlar, shift_balandligi, sifat, xonalar_soni):
        self.kenglik = kenglik  # metr
        self.uzunlik = uzunlik  # metr
        self.qavatlar = qavatlar
        self.shift_balandligi = shift_balandligi  # har bir qavat balandligi
        self.sifat = sifat
        self.xonalar_soni = xonalar_soni

        # Hisoblangan o'lchamlar
        self.umumiy_maydon = kenglik * uzunlik * qavatlar  # m²
        self.perimetr = 2 * (kenglik + uzunlik)  # m
        self.umumiy_balandlik = shift_balandligi * qavatlar  # m

        # Standart qurilish konstantalari
        self.POYDEVOR_CHUQURLIGI = 0.8  # metr (standart tasmali poydevor)
        self.POYDEVOR_ENI = 0.4  # metr
        self.DEVOR_QALINLIGI = 0.38  # metr (1.5 g'isht qalinligi)
        self.DERAZA_ESHIK_NISBATI = 0.15  # 15% devorlarda oyna va eshiklar
        self.TOM_QIYALIGI = 1.3  # 30% qo'shimcha qiyalik uchun
        self.GISHT_HAJMI = 0.25 * 0.12 * 0.065  # standart g'isht o'lchami (m³)
        self.OHAK_NISBATI = 0.25  # 25% ohak g'ishtchilikda

        # Material narxlari bazasi (so'm, haqiqiy nisbatlar)
        self.narxlar = self._narxlar_bazasi()

    def _narxlar_bazasi(self):
        """Sifat darajasiga qarab material narxlarini qaytaradi"""
        narxlar = {
            'Iqtisodiy': {
                'beton_m3': 850000,
                'armatura_tonna': 6500000,
                'shagal_mashina': 1800000,
                'gisht_1000': 3200000,
                'sement_qop': 75000,
                'qum_m3': 150000,
                'yogoch_m3': 2800000,
                'tom_qoplamasi_m2': 120000,
                'issiqlik_m2': 80000,
                'gips_qop': 60000,
                'shpaklevka_qop': 90000,
                'boyo_litr': 45000,
                'pol_qoplamasi_m2': 180000,
                'sim_metr': 8000,
                'quvur_metr': 25000,
                'ish_qora_m2': 350000,
                'ish_tamirlash_m2': 280000
            },
            'Standart': {
                'beton_m3': 950000,
                'armatura_tonna': 6500000,
                'shagal_mashina': 1800000,
                'gisht_1000': 4800000,
                'sement_qop': 85000,
                'qum_m3': 150000,
                'yogoch_m3': 3500000,
                'tom_qoplamasi_m2': 180000,
                'issiqlik_m2': 120000,
                'gips_qop': 75000,
                'shpaklevka_qop': 110000,
                'boyo_litr': 65000,
                'pol_qoplamasi_m2': 320000,
                'sim_metr': 12000,
                'quvur_metr': 35000,
                'ish_qora_m2': 420000,
                'ish_tamirlash_m2': 350000
            },
            'Premium': {
                'beton_m3': 1100000,
                'armatura_tonna': 6500000,
                'shagal_mashina': 1800000,
                'gisht_1000': 6800000,
                'sement_qop': 95000,
                'qum_m3': 150000,
                'yogoch_m3': 4800000,
                'tom_qoplamasi_m2': 350000,
                'issiqlik_m2': 180000,
                'gips_qop': 90000,
                'shpaklevka_qop': 140000,
                'boyo_litr': 95000,
                'pol_qoplamasi_m2': 580000,
                'sim_metr': 18000,
                'quvur_metr': 55000,
                'ish_qora_m2': 550000,
                'ish_tamirlash_m2': 480000
            }
        }
        return narxlar[self.sifat]

    # ========================================================================
    # POYDEVOR HISOBLARI
    # ========================================================================

    def poydevor_hisoblash(self):
        """
        Tasmali poydevor hajm formulalari orqali hisoblanadi.
        Poydevor tashqi perimetr + ichki yukni ko'taruvchi devorlar bo'ylab o'tadi.
        """
        # Tashqi perimetr poydevori
        tashqi_hajm = self.perimetr * self.POYDEVOR_ENI * self.POYDEVOR_CHUQURLIGI

        # Ichki yukni ko'taruvchi devorlar (1-2 ta asosiy tayanchlar)
        ichki_uzunlik = self.uzunlik * (1 if self.kenglik < 10 else 2)
        ichki_hajm = ichki_uzunlik * self.POYDEVOR_ENI * self.POYDEVOR_CHUQURLIGI

        # Umumiy beton hajmi (m³)
        beton_hajmi = tashqi_hajm + ichki_hajm

        # Armatura hisoblash: har m³ betonga 80 kg (standart mustahkamlash)
        armatura_tonnasi = (beton_hajmi * 80) / 1000

        # Shag'al asosi: 200mm qalinlik, 600mm kenglik
        shagal_hajmi = (self.perimetr + ichki_uzunlik) * 0.6 * 0.2
        # Mashina sig'imi: 10 m³
        shagal_mashinalar = math.ceil(shagal_hajmi / 10)

        return {
            'beton_m3': round(beton_hajmi, 2),
            'armatura_tonna': round(armatura_tonnasi, 3),
            'shagal_mashinalar': shagal_mashinalar
        }

    # ========================================================================
    # DEVOR HISOBLARI (G'ISHTCHILIK)
    # ========================================================================

    def devor_hisoblash(self):
        """
        G'isht va ohak talabini sof devor maydoni asosida hisoblaydi.
        Formula: (Perimetr × Balandlik) - (Deraza + Eshiklar)
        """
        # Yalpi devor maydoni (barcha qavatlar)
        yalpi_devor_maydoni = self.perimetr * self.umumiy_balandlik

        # Ichki ajratuvchi devorlar (pol maydonining 20% bo'limlar kerak)
        ichki_devorlar_uzunligi = (self.kenglik * self.uzunlik * 0.2) ** 0.5 * self.xonalar_soni * 0.5
        ichki_devor_maydoni = ichki_devorlar_uzunligi * self.umumiy_balandlik * 0.5  # Yarim qalinlik

        # Umumiy yalpi maydon
        umumiy_yalpi_maydon = yalpi_devor_maydoni + ichki_devor_maydoni

        # Oyna va eshiklarni ayirish
        sof_devor_maydoni = umumiy_yalpi_maydon * (1 - self.DERAZA_ESHIK_NISBATI)

        # Devor hajmi (m³)
        devor_hajmi = sof_devor_maydoni * self.DEVOR_QALINLIGI

        # G'isht soni hisoblash
        # Ohak bo'g'inlarini hisobga olgan holda: effektiv g'isht 0.26 × 0.13 × 0.075 m
        effektiv_gisht_hajmi = 0.26 * 0.13 * 0.075
        gisht_soni = devor_hajmi / effektiv_gisht_hajmi

        # Ohak hisoblash
        # G'ishtchilik ohaki uchun sement-qum nisbati 1:4
        ohak_hajmi = devor_hajmi * self.OHAK_NISBATI  # m³
        sement_qoplari = math.ceil(ohak_hajmi * 7)  # har m³ uchun 7 qop
        qum_hajmi = ohak_hajmi * 1.3  # 30% qo'shimcha zichlash uchun

        return {
            'sof_devor_maydoni': round(sof_devor_maydoni, 2),
            'gisht_soni': round(gisht_soni, 0),
            'sement_qoplari': sement_qoplari,
            'qum_m3': round(qum_hajmi, 2)
        }

    # ========================================================================
    # TOM HISOBLARI
    # ========================================================================

    def tom_hisoblash(self):
        """
        Tom materiallarini qiyalik va yelka hisobga olib hisoblaydi.
        """
        # Asosiy tom maydoni
        asosiy_maydon = self.kenglik * self.uzunlik

        # Qiyalik koeffitsienti bilan haqiqiy tom maydoni
        tom_maydoni = asosiy_maydon * self.TOM_QIYALIGI

        # Yog'och/balka konstruktsiyasi hisoblash
        # Stropillar: har 0.6m oralig'ida
        stropil_soni = math.ceil(self.uzunlik / 0.6)
        stropil_uzunligi = (self.kenglik / 2) * 1.2  # Qiyalikni hisobga olgan holda

        # Obreshetka: 3-4 ta gorizontal tayanchlar
        obreshetka_soni = 4
        obreshetka_uzunligi = self.uzunlik

        # Yog'och hajmi (50mm × 150mm kesim deb hisoblab)
        yogoch_hajmi = ((stropil_soni * stropil_uzunligi * 0.05 * 0.15) +
                        (obreshetka_soni * obreshetka_uzunligi * 0.05 * 0.15))

        # Tom qoplamasi materiali (10% chiqindi bilan)
        qoplama_maydoni = tom_maydoni * 1.1

        # Issiqlik izolyatsiyasi (tom maydoni bilan bir xil)
        issiqlik_maydoni = tom_maydoni

        return {
            'yogoch_m3': round(yogoch_hajmi, 3),
            'qoplama_m2': round(qoplama_maydoni, 2),
            'issiqlik_m2': round(issiqlik_maydoni, 2)
        }

    # ========================================================================
    # ICHKI TAMIRLASH HISOBLARI
    # ========================================================================

    def tamirlash_hisoblash(self):
        """
        Ichki tamirlash materiallarini hisoblaydi.
        """
        # Suvoq qilinishi kerak bo'lgan umumiy devor maydoni
        devor_malumotlari = self.devor_hisoblash()
        suvoq_maydoni = devor_malumotlari['sof_devor_maydoni'] * 2  # Ichki devorlarning ikkala tomoni

        # Suvoq hisoblash (Rotband/Gips)
        # Qamrov: 1 qop (30kg) 10mm qalinlikda 3.5 m² ni qoplaydi
        suvoq_qoplari = math.ceil(suvoq_maydoni / 3.5)

        # Shpaklevka (Shpaklevka) - 2 qatlam
        # Qamrov: 1 qop (20kg) 1mm qalinlikda 10 m² ni qoplaydi
        shpaklevka_qoplari = math.ceil((suvoq_maydoni * 2) / 10)

        # Bo'yoq hisoblash
        # Qamrov: 1 litr 10 m² ni qoplaydi (2 qatlam)
        boyo_litrlar = math.ceil((suvoq_maydoni * 2) / 10)

        # Pol qoplamasi (umumiy pol maydoni)
        pol_maydoni = self.umumiy_maydon * 1.05  # 5% chiqindi

        return {
            'suvoq_maydoni': round(suvoq_maydoni, 2),
            'suvoq_qoplari': suvoq_qoplari,
            'shpaklevka_qoplari': shpaklevka_qoplari,
            'boyo_litrlar': boyo_litrlar,
            'pol_m2': round(pol_maydoni, 2)
        }

    # ========================================================================
    # ELEKTR VA SANITARIYA TIZIMLARI
    # ========================================================================

    def tizimlar_hisoblash(self):
        """
        Elektr va sanitariya talablarini taxminiy hisoblab chiqaradi.
        """
        # Elektr simlari
        # Formula: (Perimetr × Qavatlar × 3) gorizontal + vertikal yo'nalishlar uchun
        sim_uzunligi = (self.perimetr * self.qavatlar * 3) + (self.umumiy_balandlik * 10)

        # Sanitariya quvurlari
        # Asosiy ta'minot + kanalizatsiya: taxminan har xona uchun 15m
        quvur_uzunligi = self.xonalar_soni * 15 + (self.umumiy_balandlik * 4)

        return {
            'sim_metr': round(sim_uzunligi, 0),
            'quvur_metr': round(quvur_uzunligi, 0)
        }

    # ========================================================================
    # ISH HAQI HISOBLARI
    # ========================================================================

    def ishhaqi_hisoblash(self):
        """
        Qora ish (konstruktsiya) va tamirlash uchun ish haqini alohida hisoblaydi.
        """
        # Qora ish (Korobka): Poydevor + Devorlar + Tom konstruktsiyasi
        qora_ish_maydoni = self.umumiy_maydon

        # Tamirlash (Remont): Suvoq, pol, bo'yoq, tizimlar
        tamirlash_maydoni = self.umumiy_maydon

        return {
            'qora_ish_maydoni': qora_ish_maydoni,
            'tamirlash_maydoni': tamirlash_maydoni
        }

    # ========================================================================
    # ASOSIY SMETA GENERATSIYA METODI
    # ========================================================================

    def smeta_yaratish(self):
        """
        To'liq smeta (xarajatlar ro'yxati) yaratadi
        """
        poydevor = self.poydevor_hisoblash()
        devorlar = self.devor_hisoblash()
        tom = self.tom_hisoblash()
        tamirlash = self.tamirlash_hisoblash()
        tizimlar = self.tizimlar_hisoblash()
        ishhaqi = self.ishhaqi_hisoblash()

        # Batafsil qatorlar ro'yxati
        qatorlar = []

        # === POYDEVOR ===
        qatorlar.append({
            'Kategoriya': '🏗️ Poydevor',
            'Material': 'Beton (Tasmali Poydevor)',
            'Miqdor': poydevor['beton_m3'],
            'O\'lchov': 'm³',
            'Birlik Narxi': self.narxlar['beton_m3'],
            'Jami': poydevor['beton_m3'] * self.narxlar['beton_m3']
        })

        qatorlar.append({
            'Kategoriya': '🏗️ Poydevor',
            'Material': 'Armatura/Po\'lat',
            'Miqdor': poydevor['armatura_tonna'],
            'O\'lchov': 'tonna',
            'Birlik Narxi': self.narxlar['armatura_tonna'],
            'Jami': poydevor['armatura_tonna'] * self.narxlar['armatura_tonna']
        })

        qatorlar.append({
            'Kategoriya': '🏗️ Poydevor',
            'Material': 'Shag\'al Asosi',
            'Miqdor': poydevor['shagal_mashinalar'],
            'O\'lchov': 'mashina',
            'Birlik Narxi': self.narxlar['shagal_mashina'],
            'Jami': poydevor['shagal_mashinalar'] * self.narxlar['shagal_mashina']
        })

        # === DEVORLAR (G'ISHTCHILIK) ===
        qatorlar.append({
            'Kategoriya': '🧱 Devorlar',
            'Material': f'{self.sifat} G\'isht',
            'Miqdor': devorlar['gisht_soni'] / 1000,
            'O\'lchov': '1000 dona',
            'Birlik Narxi': self.narxlar['gisht_1000'],
            'Jami': (devorlar['gisht_soni'] / 1000) * self.narxlar['gisht_1000']
        })

        qatorlar.append({
            'Kategoriya': '🧱 Devorlar',
            'Material': 'Sement (M400)',
            'Miqdor': devorlar['sement_qoplari'],
            'O\'lchov': 'qop (50kg)',
            'Birlik Narxi': self.narxlar['sement_qop'],
            'Jami': devorlar['sement_qoplari'] * self.narxlar['sement_qop']
        })

        qatorlar.append({
            'Kategoriya': '🧱 Devorlar',
            'Material': 'Qum (Ohak uchun)',
            'Miqdor': devorlar['qum_m3'],
            'O\'lchov': 'm³',
            'Birlik Narxi': self.narxlar['qum_m3'],
            'Jami': devorlar['qum_m3'] * self.narxlar['qum_m3']
        })

        # === TOM ===
        qatorlar.append({
            'Kategoriya': '🏠 Tom',
            'Material': 'Yog\'och/Balkalar (Konstruktsiya)',
            'Miqdor': tom['yogoch_m3'],
            'O\'lchov': 'm³',
            'Birlik Narxi': self.narxlar['yogoch_m3'],
            'Jami': tom['yogoch_m3'] * self.narxlar['yogoch_m3']
        })

        qatorlar.append({
            'Kategoriya': '🏠 Tom',
            'Material': f'{self.sifat} Tom Qoplamasi',
            'Miqdor': tom['qoplama_m2'],
            'O\'lchov': 'm²',
            'Birlik Narxi': self.narxlar['tom_qoplamasi_m2'],
            'Jami': tom['qoplama_m2'] * self.narxlar['tom_qoplamasi_m2']
        })

        qatorlar.append({
            'Kategoriya': '🏠 Tom',
            'Material': 'Issiqlik Izolyatsiyasi',
            'Miqdor': tom['issiqlik_m2'],
            'O\'lchov': 'm²',
            'Birlik Narxi': self.narxlar['issiqlik_m2'],
            'Jami': tom['issiqlik_m2'] * self.narxlar['issiqlik_m2']
        })

        # === TAMIRLASH ===
        qatorlar.append({
            'Kategoriya': '🎨 Tamirlash',
            'Material': 'Gips Suvoq (Rotband)',
            'Miqdor': tamirlash['suvoq_qoplari'],
            'O\'lchov': 'qop (30kg)',
            'Birlik Narxi': self.narxlar['gips_qop'],
            'Jami': tamirlash['suvoq_qoplari'] * self.narxlar['gips_qop']
        })

        qatorlar.append({
            'Kategoriya': '🎨 Tamirlash',
            'Material': 'Shpaklevka',
            'Miqdor': tamirlash['shpaklevka_qoplari'],
            'O\'lchov': 'qop (20kg)',
            'Birlik Narxi': self.narxlar['shpaklevka_qop'],
            'Jami': tamirlash['shpaklevka_qoplari'] * self.narxlar['shpaklevka_qop']
        })

        qatorlar.append({
            'Kategoriya': '🎨 Tamirlash',
            'Material': 'Ichki Bo\'yoq',
            'Miqdor': tamirlash['boyo_litrlar'],
            'O\'lchov': 'litr',
            'Birlik Narxi': self.narxlar['boyo_litr'],
            'Jami': tamirlash['boyo_litrlar'] * self.narxlar['boyo_litr']
        })

        qatorlar.append({
            'Kategoriya': '🎨 Tamirlash',
            'Material': f'{self.sifat} Pol Qoplamasi',
            'Miqdor': tamirlash['pol_m2'],
            'O\'lchov': 'm²',
            'Birlik Narxi': self.narxlar['pol_qoplamasi_m2'],
            'Jami': tamirlash['pol_m2'] * self.narxlar['pol_qoplamasi_m2']
        })

        # === TIZIMLAR ===
        qatorlar.append({
            'Kategoriya': '⚡ Elektr',
            'Material': 'Simlar (Kabel)',
            'Miqdor': tizimlar['sim_metr'],
            'O\'lchov': 'metr',
            'Birlik Narxi': self.narxlar['sim_metr'],
            'Jami': tizimlar['sim_metr'] * self.narxlar['sim_metr']
        })

        qatorlar.append({
            'Kategoriya': '🚰 Sanitariya',
            'Material': 'Quvurlar (PVC/PPR)',
            'Miqdor': tizimlar['quvur_metr'],
            'O\'lchov': 'metr',
            'Birlik Narxi': self.narxlar['quvur_metr'],
            'Jami': tizimlar['quvur_metr'] * self.narxlar['quvur_metr']
        })

        # === ISH HAQI ===
        qatorlar.append({
            'Kategoriya': '👷 Ish haqi',
            'Material': 'Qora Ish (Korobka)',
            'Miqdor': ishhaqi['qora_ish_maydoni'],
            'O\'lchov': 'm²',
            'Birlik Narxi': self.narxlar['ish_qora_m2'],
            'Jami': ishhaqi['qora_ish_maydoni'] * self.narxlar['ish_qora_m2']
        })

        qatorlar.append({
            'Kategoriya': '👷 Ish haqi',
            'Material': 'Tamirlash Ishlari (Remont)',
            'Miqdor': ishhaqi['tamirlash_maydoni'],
            'O\'lchov': 'm²',
            'Birlik Narxi': self.narxlar['ish_tamirlash_m2'],
            'Jami': ishhaqi['tamirlash_maydoni'] * self.narxlar['ish_tamirlash_m2']
        })

        return pd.DataFrame(qatorlar)


# ============================================================================
# REJALI VIZUALIZATSIYA
# ============================================================================

def reja_chizish(kenglik, uzunlik, xonalar_soni, qavatlar):
    """
    Professional arxitektura rejasi uslubida pol rejasini yaratadi.
    Ichki bo'shliqni mantiqiy xonalarga avtomatik bo'ladi.
    """
    fig, ax = plt.subplots(figsize=(12, 10), facecolor='#f8f9fa')
    ax.set_facecolor('#ffffff')

    # Grafikni sozlash
    ax.set_xlim(-1, kenglik + 1)
    ax.set_ylim(-1, uzunlik + 1)
    ax.set_aspect('equal')
    ax.grid(True, color='#e9ecef', linewidth=0.5, alpha=0.7)

    # Tashqi devorlarni chizish (qalin chiziqlar)
    tashqi_devor = patches.Rectangle((0, 0), kenglik, uzunlik,
                                     linewidth=5, edgecolor='#2c3e50',
                                     facecolor='#ecf0f1', linestyle='-')
    ax.add_patch(tashqi_devor)

    # Tashqi devorlar bo'ylab o'lchamlar
    ax.annotate(f'{kenglik}m', xy=(kenglik / 2, -0.5), ha='center',
                fontsize=13, color='#2c3e50', weight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='#fff', edgecolor='#2c3e50'))
    ax.annotate(f'{uzunlik}m', xy=(-0.5, uzunlik / 2), ha='center',
                rotation=90, fontsize=13, color='#2c3e50', weight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='#fff', edgecolor='#2c3e50'))

    # Xonalarni algoritmik tarzda bo'lish
    if xonalar_soni >= 2:
        # Yashash xonasi (eng katta, chap tomon)
        yashash_kengligi = kenglik * 0.6
        ax.plot([yashash_kengligi, yashash_kengligi], [0, uzunlik],
                color='#3498db', linewidth=3, linestyle='-')
        ax.text(yashash_kengligi / 2, uzunlik / 2, 'Yashash Xonasi',
                ha='center', va='center', fontsize=12, color='#2c3e50', weight='bold',
                bbox=dict(boxstyle='round', facecolor='#e3f2fd', alpha=0.9, edgecolor='#3498db', linewidth=2))

        # O'ng tomonni bo'lish
        if xonalar_soni >= 3:
            # Oshxona (yuqori o'ng)
            oshxona_balandligi = uzunlik * 0.5
            ax.plot([yashash_kengligi, kenglik], [oshxona_balandligi, oshxona_balandligi],
                    color='#3498db', linewidth=3, linestyle='-')
            ax.text(yashash_kengligi + (kenglik - yashash_kengligi) / 2, uzunlik * 0.75, 'Oshxona',
                    ha='center', va='center', fontsize=11, color='#2c3e50', weight='bold',
                    bbox=dict(boxstyle='round', facecolor='#fff3e0', alpha=0.9, edgecolor='#ff9800', linewidth=2))

            # Hammom (pastki o'ng)
            if xonalar_soni >= 4:
                hammom_kengligi = (kenglik - yashash_kengligi) * 0.4
                ax.plot([yashash_kengligi + hammom_kengligi, yashash_kengligi + hammom_kengligi],
                        [0, oshxona_balandligi], color='#3498db', linewidth=3, linestyle='-')
                ax.text(yashash_kengligi + hammom_kengligi / 2, oshxona_balandligi * 0.5, 'Hammom',
                        ha='center', va='center', fontsize=10, color='#2c3e50', weight='bold',
                        bbox=dict(boxstyle='round', facecolor='#e1f5fe', alpha=0.9, edgecolor='#03a9f4', linewidth=2))

                # Yotoq xonasi (qolgan joy)
                ax.text(yashash_kengligi + hammom_kengligi + (kenglik - yashash_kengligi - hammom_kengligi) / 2,
                        oshxona_balandligi * 0.5, 'Yotoq Xonasi',
                        ha='center', va='center', fontsize=10, color='#2c3e50', weight='bold',
                        bbox=dict(boxstyle='round', facecolor='#f3e5f5', alpha=0.9, edgecolor='#9c27b0', linewidth=2))

    # Sarlavha va qavat ko'rsatkichi
    sarlavha = f'POL REJASI - {qavatlar} Qavat | Umumiy Maydon: {kenglik * uzunlik * qavatlar:.1f} m²'
    ax.text(kenglik / 2, uzunlik + 0.7, sarlavha,
            ha='center', fontsize=16, color='#2c3e50', weight='bold',
            bbox=dict(boxstyle='round,pad=1', facecolor='#fff', edgecolor='#2c3e50', linewidth=2))

    # Kompas (yo'nalish ko'rsatkichi)
    kompas_x, kompas_y = kenglik + 0.5, uzunlik - 0.5
    ax.annotate('Sh', xy=(kompas_x, kompas_y + 0.3), ha='center',
                fontsize=14, color='#e74c3c', weight='bold')
    ax.arrow(kompas_x, kompas_y, 0, 0.2, head_width=0.1,
             head_length=0.05, fc='#e74c3c', ec='#e74c3c', linewidth=2)

    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color('#95a5a6')
        spine.set_linewidth(2)

    plt.tight_layout()
    return fig


# ============================================================================
# STREAMLIT ILOVASI
# ============================================================================

def main():
    st.set_page_config(
        page_title="Qurilish Xarajatlari Kalkulyatori",
        page_icon="🏗️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Maxsus CSS dizayn
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');

        * {
            font-family: 'Poppins', sans-serif;
        }

        .main-header {
            font-size: 3rem;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
            font-weight: 700;
            margin-bottom: 0.5rem;
            padding: 1rem;
        }

        .sub-header {
            font-size: 1.3rem;
            color: #6c757d;
            text-align: center;
            margin-bottom: 2rem;
            font-weight: 400;
        }

     .total-cost {
    font-size: 3.5rem;
    color: #000;
    font-weight: 700;
    padding: 3rem;
    background: linear-gradient(135deg, #e0f7fa 0%, #e8f5e9 100%);
    border-radius: 20px;
    border: 3px solid #00bcd4;
}

        .stButton>button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-weight: 600;
            border-radius: 10px;
            padding: 0.75rem 2rem;
            border: none;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
            transition: all 0.3s ease;
        }

        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
        }

        .sidebar .sidebar-content {
            background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
        }

        [data-testid="stMetricValue"] {
            font-size: 2rem;
            font-weight: 700;
            color: #667eea;
        }

        .stDataFrame {
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        }

        h1, h2, h3 {
            color: #2c3e50;
            font-weight: 600;
        }

        .info-card {
            background: white;
            padding: 1.5rem;
            border-radius: 15px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
            margin-bottom: 1rem;
            border-left: 5px solid #667eea;
        }

        .info-card h3 {
            color: #667eea;
            margin-bottom: 1rem;
        }
                
                .info-card p,
.info-card li {
    color: #1f2937; /* slate-800 */
    font-size: 1rem;
}
        </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="main-header">🏗️ Building AI</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="sub-header">📐 Muhandislik Hisoblari | 💎 Real Narxlar | 🎯 Professional Smeta</div>',
                unsafe_allow_html=True)

    # ========================================================================
    # SIDEBAR - FOYDALANUVCHI KIRITMALARI
    # ========================================================================

    with st.sidebar:
        st.markdown("### 📋 Loyiha Parametrlari")
        st.markdown("---")

        st.markdown("#### 📐 Bino O'lchamlari")
        kenglik = st.number_input("🔹 Kenglik (metr)", min_value=5.0, max_value=30.0,
                                  value=10.0, step=0.5, help="Binoning kengligi metr hisobida")
        uzunlik = st.number_input("🔹 Uzunlik (metr)", min_value=5.0, max_value=30.0,
                                  value=12.0, step=0.5, help="Binoning uzunligi metr hisobida")

        st.markdown("---")
        st.markdown("#### 🏢 Konstruktsiya Tuzilishi")
        qavatlar = st.selectbox("🔹 Qavatlar Soni", [1, 2, 3], index=0,
                                help="Binoning umumiy qavatlar soni")
        shift_balandligi = st.selectbox("🔹 Shift Balandligi (m)", [2.7, 3.0, 3.5], index=1,
                                        help="Har bir qavatning ichki balandligi")

        st.markdown("---")
        st.markdown("#### 💎 Material Sifati")
        sifat = st.radio(
            "🔹 Sifat Darajasi",
            ["Iqtisodiy", "Standart", "Premium"],
            index=1,
            help="Iqtisodiy: Oddiy materiallar | Standart: O'rta sifat | Premium: Yuqori sifat"
        )

        sifat_tavsif = {
            "Iqtisodiy": "💰 Oddiy g'isht, Shifer tom, Arzon tugatish",
            "Standart": "⭐ Yaxshi g'isht, Profnastil, O'rta tugatish",
            "Premium": "💎 Gazobeton, Keramika, Yuqori sifat"
        }
        st.info(sifat_tavsif[sifat])

        st.markdown("---")
        st.markdown("#### 🏠 Ichki Rejalashtirish")
        xonalar_soni = st.slider("🔹 Xonalar Soni", min_value=1, max_value=8,
                                 value=4, step=1, help="Ichki xonalar soni")

        if st.button("🏗️ Konstruktor", use_container_width=True):
            st.session_state.page = "konstruktor"

        if st.button("🧮 SMETA YARATISH", use_container_width=True):
            st.session_state.page = "smeta"


    # ========================================================================
    # ASOSIY KONTENT MAYDONI
    # ========================================================================

    if st.session_state.page == "smeta":
        with st.spinner("⏳ Muhandislik formulalari asosida hisoblanyapti..."):
            # Kalkulyatorni ishga tushirish
            kalkulyator = QurilishKalkulyatori(
                kenglik=kenglik,
                uzunlik=uzunlik,
                qavatlar=qavatlar,
                shift_balandligi=shift_balandligi,
                sifat=sifat,
                xonalar_soni=xonalar_soni
            )

            # Smeta yaratish
            df_smeta = kalkulyator.smeta_yaratish()

            # Umumiy xarajat
            umumiy_xarajat = df_smeta['Jami'].sum()

            # Umumiy xarajatni ko'rsatish
            st.markdown(f'''
                <div class="total-cost">
                    💰 UMUMIY LOYIHA XARAJATI<br>
                    <span style="color: #11998e;">{umumiy_xarajat:,.0f} SO'M</span><br>
                    <span style="font-size: 1.5rem; color: #6c757d;">${umumiy_xarajat / 12700:,.0f} USD</span>
                </div>
            ''', unsafe_allow_html=True)

            # Ikkita ustun yaratish
            kol1, kol2 = st.columns([1.5, 1])

            with kol1:
                st.markdown("### 📋 Batafsil Smeta (Material Ro'yxati)")

                # Jadval uchun ma'lumotlarni formatlash
                df_korsatish = df_smeta.copy()
                df_korsatish['Miqdor'] = df_korsatish['Miqdor'].apply(lambda x: f"{x:,.2f}")
                df_korsatish['Birlik Narxi'] = df_korsatish['Birlik Narxi'].apply(lambda x: f"{x:,.0f} so'm")
                df_korsatish['Jami'] = df_korsatish['Jami'].apply(lambda x: f"{x:,.0f} so'm")

                st.dataframe(df_korsatish, use_container_width=True, height=600)

                # Kategoriya bo'yicha xulosa
                st.markdown("### 📊 Kategoriyalar Bo'yicha Taqsimot")
                kategoriya_xulosa = df_smeta.groupby('Kategoriya')['Jami'].sum().reset_index()
                kategoriya_xulosa.columns = ['Kategoriya', 'Jami Xarajat']
                kategoriya_xulosa['Foiz'] = (kategoriya_xulosa['Jami Xarajat'] / umumiy_xarajat * 100).round(1)
                kategoriya_xulosa['Jami Xarajat'] = kategoriya_xulosa['Jami Xarajat'].apply(lambda x: f"{x:,.0f} so'm")
                kategoriya_xulosa['Foiz'] = kategoriya_xulosa['Foiz'].apply(lambda x: f"{x}%")

                st.dataframe(kategoriya_xulosa, use_container_width=True, hide_index=True)

            with kol2:
                st.markdown("### 🏠 Arxitektura Rejasi")
                fig = reja_chizish(kenglik, uzunlik, xonalar_soni, qavatlar)
                st.pyplot(fig)

                # Asosiy ko'rsatkichlar
                st.markdown("### 📈 Asosiy Ko'rsatkichlar")
                metrika_kol1, metrika_kol2 = st.columns(2)

                with metrika_kol1:
                    st.metric("Umumiy Maydon", f"{kalkulyator.umumiy_maydon:.1f} m²",
                              help="Barcha qavatlarning umumiy maydoni")
                    st.metric("Perimetr", f"{kalkulyator.perimetr:.1f} m",
                              help="Binoning tashqi perimetri")
                    st.metric("Umumiy Balandlik", f"{kalkulyator.umumiy_balandlik:.1f} m",
                              help="Barcha qavatlar balandligi")

                with metrika_kol2:
                    st.metric("Sifat Darajasi", sifat)
                    st.metric("Xonalar", xonalar_soni)
                    kvadrat_narxi = umumiy_xarajat / kalkulyator.umumiy_maydon
                    st.metric("1 m² Narxi", f"{kvadrat_narxi:,.0f} so'm",
                              help="Kvadrat metr narxi")

                # Qo'shimcha ma'lumot kartochkalari
                st.markdown("---")
                st.markdown("#### 💡 Loyiha Ma'lumotlari")

                st.markdown(f"""
                <div class="info-card">
                    <h4 style="color: #667eea; margin-bottom: 0.5rem;">🏗️ Qora Ish</h4>
                    <p style="font-size: 1.1rem; margin: 0;">Poydevor, Devorlar, Tom</p>
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div class="info-card">
                    <h4 style="color: #667eea; margin-bottom: 0.5rem;">🎨 Tamirlash</h4>
                    <p style="font-size: 1.1rem; margin: 0;">Suvoq, Bo'yoq, Pol qoplama</p>
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div class="info-card">
                    <h4 style="color: #667eea; margin-bottom: 0.5rem;">⚡ Kommunikatsiyalar</h4>
                    <p style="font-size: 1.1rem; margin: 0;">Elektr, Suv, Kanalizatsiya</p>
                </div>
                """, unsafe_allow_html=True)

            # ================================================================
            # YUKLAB OLISH BO'LIMI
            # ================================================================

            st.markdown("---")
            st.markdown("### 💾 Smetani Yuklab Olish")

            # CSV uchun tayyorlash
            csv_bufer = BytesIO()
            df_smeta.to_csv(csv_bufer, index=False, encoding='utf-8-sig')
            csv_malumot = csv_bufer.getvalue()

            # Xulosani CSV ga qo'shish
            xulosa_matn = f"\n\nLOYIHA XULOSA\n"
            xulosa_matn += f"O'lchamlar: {kenglik}m × {uzunlik}m\n"
            xulosa_matn += f"Qavatlar: {qavatlar}\n"
            xulosa_matn += f"Sifat: {sifat}\n"
            xulosa_matn += f"Umumiy Xarajat: {umumiy_xarajat:,.0f} so'm\n"
            xulosa_matn += f"1 m² Narxi: {kvadrat_narxi:,.0f} so'm\n"

            yakuniy_csv = csv_malumot.decode('utf-8-sig') + xulosa_matn

            kol_yuklab1, kol_yuklab2, kol_yuklab3 = st.columns([1, 2, 1])

            with kol_yuklab2:
                st.download_button(
                    label="📥 BATAFSIL SMETANI YUKLAB OLISH (CSV)",
                    data=yakuniy_csv.encode('utf-8-sig'),
                    file_name=f"qurilish_smeta_{kenglik}x{uzunlik}_{sifat}.csv",
                    mime="text/csv",
                    use_container_width=True
                )

    elif st.session_state.page == "konstruktor":
        st.set_page_config(
            page_title="🏗️ Uy Konstruktor",
            page_icon="🏗️",
            layout="wide"
        )

        # =======================
        # STYLING
        # =======================
        st.markdown("""
        <style>
        .title {
            font-size: 3rem;
            font-weight: 700;
            text-align: center;
            color: #2c3e50;
            margin-bottom: 1rem;
        }
        .subtitle {
            text-align: center;
            font-size: 1.2rem;
            color: #6c757d;
        }
        </style>
        """, unsafe_allow_html=True)

        st.markdown('<div class="title">🏗️ Uy Rejasi Konstruktor</div>', unsafe_allow_html=True)
        st.markdown('<div class="subtitle">Xonalarni qo‘lda chizing — smeta avtomatik tayyorlanadi</div>', unsafe_allow_html=True)

        # =======================
        # SIDEBAR
        # =======================
        with st.sidebar:
            st.header("🔧 Asboblar")

            drawing_mode = st.selectbox(
                "Chizish rejimi",
                ("rect", "line", "transform")
            )

            stroke_width = st.slider("Chiziq qalinligi", 1, 5, 2)
            stroke_color = st.color_picker("Chiziq rangi", "#000000")
            fill_color = st.color_picker("Xona rangi", "#90caf9")

            real_scale = st.number_input(
                "1 piksel = nechta metr?",
                min_value=0.01,
                value=0.05,
                step=0.01
            )

            st.markdown("---")
            st.info("📐 Xonalarni **to‘rtburchak (rect)** qilib chizing")

        # =======================
        # CANVAS
        # =======================
        canvas_result = st_canvas(
            fill_color=fill_color,
            stroke_width=stroke_width,
            stroke_color=stroke_color,
            background_color="#ffffff",
            update_streamlit=True,
            height=600,
            width=1031,
            drawing_mode=drawing_mode,
            key="canvas",
        )

        # =======================
        # XONALAR HISOBI
        # =======================
        st.markdown("## 📐 Xonalar Hisobi")

        xonalar = []

        if canvas_result.json_data is not None:
            objects = canvas_result.json_data["objects"]

            for i, obj in enumerate(objects):
                if obj["type"] == "rect":
                    width_px = obj["width"]
                    height_px = obj["height"]

                    width_m = width_px * real_scale
                    height_m = height_px * real_scale
                    area = width_m * height_m

                    xonalar.append({
                        "Xona": f"Xona {i+1}",
                        "Kenglik (m)": round(width_m, 2),
                        "Uzunlik (m)": round(height_m, 2),
                        "Maydon (m²)": round(area, 2)
                    })

        if xonalar:
            df = pd.DataFrame(xonalar)
            st.dataframe(df, use_container_width=True)

            umumiy_maydon = df["Maydon (m²)"].sum()
            st.success(f"🏠 Umumiy foydali maydon: **{umumiy_maydon:.2f} m²**")

            st.info("👉 Bu qiymatni keyin **SMETA kalkulyatoriga avtomatik uzatish mumkin**")
        else:
            st.warning("✏️ Xonalarni chizishni boshlang")

        # =======================
        # KELAJAK REJA
        # =======================
        st.markdown("---")
        st.markdown("""
        ### 🚀 Keyingi bosqichlar:
        - 🔗 Konstruktor → **Smeta avtomatik bog‘lash**
        - 🧱 Devor qalinligi asosida material hisoblash
        - 🏗️ 2-qavat qo‘shish
        - 🧊 3D (Plotly / Three.js)
        """)

    else:
        # Boshlang'ich sahifa
        st.info("👈 Chap tomondagi sozlamalardan loyiha parametrlarini kiriting va **SMETA YARATISH** tugmasini bosing.")

        kol_malumot1, kol_malumot2, kol_malumot3 = st.columns(3)

        with kol_malumot1:
            st.markdown("""
            <div class="info-card">
                <h3>🎯 Muhandislik Aniqligi</h3>
                <ul style="list-style-type: none; padding-left: 0;">
                    <li>✅ Haqiqiy muhandislik formulalari</li>
                    <li>✅ Material hajm hisoblari</li>
                    <li>✅ Sanoat standart koeffitsientlari</li>
                    <li>✅ Chiqindi faktorlari hisobga olingan</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        with kol_malumot2:
            st.markdown("""
            <div class="info-card">
                <h3>📐 To'liq Qamrov</h3>
                <ul style="list-style-type: none; padding-left: 0;">
                    <li>✅ Poydevor (beton, armatura)</li>
                    <li>✅ Devorlar (g'isht, ohak)</li>
                    <li>✅ Tom (yog'och, qoplama)</li>
                    <li>✅ Tamirlash (suvoq, bo'yoq)</li>
                    <li>✅ Tizimlar (elektr, sanitariya)</li>
                    <li>✅ Ish haqi (alohida darajalar)</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        with kol_malumot3:
            st.markdown("""
            <div class="info-card">
                <h3>💡 Smart Xususiyatlar</h3>
                <ul style="list-style-type: none; padding-left: 0;">
                    <li>✅ Sifat darajasi narxlari</li>
                    <li>✅ Avtomatik xona bo'linishi</li>
                    <li>✅ Reja vizualizatsiyasi</li>
                    <li>✅ Yuklab olinadigan smetalar</li>
                    <li>✅ 1 m² narx tahlili</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("""
        <div class="info-card">
            <h3>📚 Qo'llaniladigan Muhandislik Formulalari:</h3>
            <ul>
                <li><strong>Poydevor:</strong> Hajm = Perimetr × Eni × Chuqurligi</li>
                <li><strong>Devorlar:</strong> G'isht = (Sof Maydon × Qalinlik) / G'isht Hajmi</li>
                <li><strong>Tom:</strong> Maydon = Asosiy Maydon × Qiyalik Koeffitsienti (1.3)</li>
                <li><strong>Suvoq:</strong> Qamrov = 10mm qalinlikda 30kg qop 3.5 m² ni qoplaydi</li>
                <li><strong>Ohak:</strong> Sement-Qum Nisbati = G'ishtchilik uchun 1:4</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()