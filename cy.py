import streamlit as st
import hashlib
import time
from datetime import datetime, timedelta
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import csv
import os
import json

# Sayfa yapılandırması
st.set_page_config(
    page_title="YKS Takip Sistemi",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Tüm kullanıcı alanlarını tutarlılık için tanımlıyoruz.
FIELDNAMES = ['username', 'password', 'name', 'surname', 'grade', 'field', 'target_department', 'tyt_last_net', 'tyt_avg_net', 'ayt_last_net', 'ayt_avg_net', 'learning_style', 'learning_style_scores', 'created_at',  'detailed_nets', 'deneme_analizleri','study_program', 'topic_progress']

# Bölümlere göre arka plan resimleri
BACKGROUND_STYLES = {
    "Tıp": {
        "image": "https://images.unsplash.com/photo-1551076805-e1869033e561?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%)",
        "icon": "🩺"
    },
    "Mühendislik": {
        "image": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #4ecdc4 0%, #44a08d 100%)",
        "icon": "⚙️"
    },
    "Hukuk": {
        "image": "https://images.unsplash.com/photo-1589391886645-d51941baf7fb?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #556270 0%, #4ecdc4 100%)",
        "icon": "⚖️"
    },
    "Öğretmenlik": {
        "image": "https://images.unsplash.com/photo-1503676260728-1c00da094a0b?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #ffd89b 0%, #19547b 100%)",
        "icon": "👨‍🏫"
    },
    "İktisat": {
        "image": "https://images.unsplash.com/photo-1665686306574-1ace09918530?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #834d9b 0%, #d04ed6 100%)",
        "icon": "📈"
    },
    "Mimarlık": {
        "image": "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #5614b0 0%, #dbd65c 100%)",
        "icon": "🏛️"
    },
    "Psikoloji": {
        "image": "https://images.unsplash.com/photo-1559757148-5c350d0d3c56?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #654ea3 0%, #eaafc8 100%)",
        "icon": "🧠"
    },
    "Diş Hekimliği": {
        "image": "https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #ff5e62 0%, #ff9966 100%)",
        "icon": "🦷"
    },
    "Varsayılan": {
        "image": "https://images.unsplash.com/photo-1523240795612-9a054b0db644?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
        "gradient": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        "icon": "🎯"
    }
}

# Modern CSS
def get_custom_css(target_department):
    bg_style = BACKGROUND_STYLES.get(target_department, BACKGROUND_STYLES["Varsayılan"])
    
    return f"""
<style>
    .main-header {{
        background: linear-gradient(rgba(0,0,0,0.7), rgba(0,0,0,0.7)), url('{bg_style['image']}');
        background-size: cover;
        background-position: center;
        padding: 3rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        position: relative;
        overflow: hidden;
    }}

    .main-header::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: {bg_style['gradient']};
        opacity: 0.8;
        z-index: -1;
    }}

    .super-minimal-gauge {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.8rem 0;
        margin: 0.3rem 0;
        border-bottom: 1px solid #f0f0f0;
    }}

    .subject-name {{
        font-size: 1rem;
        font-weight: 500;
        color: #333;
    }}

    .subject-percent {{
        font-size: 1.1rem;
        font-weight: bold;
        color: #4CAF50;
        min-width: 50px;
        text-align: right;
    }}

    .gauge-container {{
        margin: 1rem 0;
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }}
    
    .psychology-test {{
        background: linear-gradient(135deg, #654ea3 0%, #eaafc8 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }}
    
    .psychology-card {{
        background: #c0392b;
        color: white;
        padding: 2rem;
        border-radius: 15px;
        border-left: 5px solid #a43a3a;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }}
    
    .stSpinner > div > span {{
        color: #654ea3 !important;
    }}
    
    .stProgress > div > div > div > div {{
        background-color: #654ea3 !important;
    }}
</style>
"""

# Tüm YKS konuları (GÜNCELLENMİŞ VE TAMAMLANDI)
YKS_TOPICS = {
    "TYT Türkçe": {
        "Anlam Bilgisi": {
            "Sözcükte Anlam": ["Gerçek Anlam", "Mecaz Anlam", "Terim Anlam", "Yan Anlam", "Eş Anlam", "Zıt Anlam", "Eş Sesli"],
            "Cümlede Anlam": ["Cümle Yorumlama", "Kesin Yargı", "Anlatım Biçimleri", "Duygu ve Düşünce", "Amaç-Sonuç", "Neden-Sonuç"],
            "Paragraf": ["Ana Fikir", "Yardımcı Fikir", "Paragraf Yapısı", "Anlatım Teknikleri", "Düşünceyi Geliştirme"]
        },
        "Dil Bilgisi": {
            "Ses Bilgisi": ["Ses Olayları", "Ünlü Uyumları"],
            "Yazım Kuralları": ["Büyük Harf", "Birleşik Kelimeler", "Sayıların Yazımı"],
            "Noktalama İşaretleri": ["Nokta, Virgül", "Noktalı Virgül", "İki Nokta", "Ünlem, Soru"]
        }
    },
    "TYT Matematik": {
        "Temel Kavramlar": {
            "Sayılar": ["Doğal Sayılar", "Tam Sayılar", "Rasyonel Sayılar", "Üslü Sayılar", "Köklü Sayılar"],
            "İşlemler": ["Temel İşlemler", "İşlem Önceliği", "Dağılma Özelliği"],
            "Problemler": ["Sayı Problemleri", "Kesir Problemleri", "Yaş Problemleri"]
        },
        "Cebir": {
            "Denklemler": ["Birinci Derece", "İkinci Derece", "Denklem Sistemleri"],
            "Eşitsizlikler": ["Basit Eşitsizlikler", "Mutlak Değer"],
            "Fonksiyonlar": ["Fonksiyon Kavramı", "Grafikler"]
        }
    },
    "TYT Geometri": {
        "Temel Geometri": {
            "Açılar": ["Açı Türleri", "Açı Ölçüleri", "Açı İlişkileri"],
            "Üçgenler": ["Üçgen Türleri", "Açıortay", "Kenarortay", "Üçgende Alan"],
            "Dörtgenler": ["Dörtgen Türleri", "Alan Hesaplamaları"]
        }
    },
    "TYT Tarih": {
        "Tarih Bilimi": {
            "İlk Çağ": ["İlk Uygarlıklar", "Tarih Öncesi"],
            "Türk Tarihi": ["İlk Türk Devletleri", "Osmanlı Tarihi"]
        }
    },
    "TYT Coğrafya": {
        "Doğal Sistemler": {
            "Coğrafi Konum": ["Matematik Konum", "Özel Konum"],
            "İklim Bilgisi": ["İklim Elemanları", "İklim Tipleri"]
        }
    },
    "TYT Felsefe": {
        "Felsefeye Giriş": {
            "Temel Kavramlar": ["Felsefe Tanımı", "Bilgi Felsefesi"],
            "Filozoflar": ["Sokrates", "Platon", "Aristo"]
        }
    },
    "TYT Din Kültürü": {
        "1. İnanç ve Temel Kavramlar": [
            "İnsan ve Din (İnanç)",
            "Vahiy ve Akıl"
        ],
        "2. İbadet ve Hayat Örneği": [
            "İbadet",
            "Hz. Muhammed'in Hayatı ve Örnekliği"
        ],
        "3. İslam Düşüncesi ve Kültür": [
            "İslam Düşüncesi ve Yorumu",
            "İslamda Değerler, Sanat ve Laiklik"
        ],
        "4. Yaşayan Dinler": [
            "Yaşayan Dinler"
        ]
    },
    "TYT Fizik": {
        "1. Fiziğe Giriş ve Maddenin Özellikleri (9. Sınıf)": {
            "Fizik Bilimine Giriş": [
                "Fiziğin Doğası, Alt Dalları",
                "Temel ve Türetilmiş Büyüklükler"
            ],
            "Madde ve Özellikleri": [
                "Kütle, Hacim, Özkütle, Dayanıklılık",
                "Adezyon, Kohezyon, Yüzey Gerilimi, Kılcallık"
            ],
        },
        "2. Kuvvet, Hareket ve Enerji (9. Sınıf)": {
            "Hareket ve Kuvvet": [
                "Konum, Yol, Yer Değiştirme, Sürat, Hız, İvme",
                "Düzgün Doğrusal Hareket",
                "Newton'un Hareket Yasaları"
            ],
            "Enerji ve Isı-Sıcaklık": [
                "İş, Güç, Enerji Çeşitleri (Kinetik, Potansiyel), Verim",
                "Enerjinin Korunumu",
                "Isı, Sıcaklık, Öz Isı, Isı İletimi",
                "Hal Değişimleri, Genleşme"
            ]
        },
        "3. Elektrik, Basınç, Dalgalar ve Optik (10. Sınıf)": {
            "Elektrik ve Manyetizma": [
                "Elektrostatik (Yük, Elektriklenme, Elektrik Alan)",
                "Elektrik Akımı, Direnç, Potansiyel Farkı, Ohm Yasası",
                "Elektrik Devreleri, Lambalar, Mıknatıslar, Manyetik Alan"
            ],
            "Basınç ve Kaldırma Kuvveti": [
                "Katı, Sıvı ve Gaz Basıncı, Pascal Prensibi, Bernoulli İlkesi",
                "Kaldırma Kuvveti"
            ],
            "Dalgalar ve Optik": [
                "Dalga Hareketi, Dalga Çeşitleri (Mekanik, Elektromanyetik)",
                "Yay, Su, Ses ve Deprem Dalgaları",
                "Işık, Gölge, Yansıma (Düzlem ve Küresel Aynalar)",
                "Kırılma, Mercekler, Renk"
            ]
        },
        "4. İleri Temel Fizik Kavramları (TYT-AYT Kesişimi)": [
            "Kuvvet ve Hareket Temelleri (Vektörler, Tork, Denge, Basit Makineler)",
            "Elektromanyetizma Temelleri (Manyetik Kuvvet, Elektromanyetik İndüksiyon)",
            "Periyodik Hareket Temelleri (Çembersel Hareket, Basit Harmonik Hareket)",
            "Dalga Mekaniği Temelleri (Kırınım, Girişim, Doppler Olayı - Temel Seviye)",
            "Modern Fizik Temelleri (Atom Fiziği Giriş, Radyoaktivite, Teknolojik Uygulamalar)"
        ]
    },
    "TYT Kimya": {
        "1. Kimya Bilimi, Atom ve Etkileşimler (9. Sınıf)": {
            "Kimya Bilimine Giriş": [
                "Kimyanın Alt Dalları ve Çalışma Alanları",
                "Laboratuvar Güvenlik Kuralları ve Semboller"
            ],
            "Atom ve Periyodik Sistem": [
                "Atom Modelleri, Atomun Yapısı (P, N, E)",
                "İzotop, İzoton, İzobar Tanecikler",
                "Periyodik Sistem Özellikleri ve Sınıflandırma"
            ],
            "Kimyasal Türler Arası Etkileşimler": [
                "Güçlü Etkileşimler (İyonik, Kovalent, Metalik Bağ)",
                "Zayıf Etkileşimler (van der Waals, Hidrojen Bağları)",
                "Fiziksel ve Kimyasal Değişimler"
            ]
        },
        "2. Madde Halleri ve Hesaplamalar (9. ve 10. Sınıf)": {
            "Maddenin Hâlleri ve Çevre Kimyası": [
                "Katı, Sıvı, Gaz, Plazma ve Hâl Değişimleri",
                "Gazların Temel Özellikleri",
                "Doğa ve Kimya (Su, Hava, Toprak Kirliliği, Geri Dönüşüm)"
            ],
            "Kimyanın Temel Kanunları ve Hesaplamalar": [
                "Kütlenin Korunumu, Sabit ve Katlı Oranlar Kanunu",
                "Mol Kavramı",
                "Kimyasal Tepkime Denklemleri, Denkleştirme",
                "Tepkime Türleri, Verim Hesaplamaları (Temel Düzey)"
            ]
        },
        "3. Karışımlar, Asitler/Bazlar ve Kimya Her Yerde (10. Sınıf)": {
            "Karışımlar ve Çözeltiler": [
                "Homojen ve Heterojen Karışımlar",
                "Çözelti Türleri, Çözünme Süreci",
                "Derişim Birimleri (Kütlece/Hacimce Yüzde)"
            ],
            "Asitler, Bazlar ve Tuzlar": [
                "Asit ve Baz Tanımları ve Özellikleri",
                "Asit-Baz Tepkimeleri, pH Kavramı",
                "Tuzlar ve Kullanım Alanları"
            ],
            "Kimya Her Yerde": [
                "Yaygın Polimerler",
                "Sabun ve Deterjanlar",
                "İlaçlar, Gıdalar, Temizlik Maddeleri"
            ]
        }
    },
    "TYT Biyoloji": {
        "1. Yaşam Bilimi ve Temel Bileşikler (9. Sınıf)": [
            "Canlıların Ortak Özellikleri",
            "Canlıların Yapısında Bulunan İnorganik Bileşikler",
            "Canlıların Yapısında Bulunan Organik Bileşikler"
        ],
        "2. Hücre, Sınıflandırma ve Âlemler (9. Sınıf)": [
            "Hücresel Yapılar ve Görevleri",
            "Hücre Zarından Madde Geçişleri",
            "Canlıların Sınıflandırılması",
            "Canlı Âlemleri"
        ],
        "3. Üreme, Kalıtım ve Genetik (10. Sınıf)": [
            "Hücre Döngüsü ve Mitoz",
            "Eşeysiz Üreme",
            "Mayoz",
            "Eşeyli Üreme",
            "Kalıtım",
            "Genetik Varyasyonlar"
        ],
        "4. Ekoloji ve Çevre (10. Sınıf)": [
            "Ekosistem Ekolojisi",
            "Güncel Çevre Sorunları",
            "Doğal Kaynakların Sürdürülebilirliği",
            "Biyolojik Çeşitliliğin Korunması"
        ]
    },
    "AYT Matematik": {
        "1. Cebir, Fonksiyonlar ve Sayı Sistemleri": [
            "Fonksiyonlar (İleri Düzey)",
            "Polinomlar",
            "2. Dereceden Denklemler",
            "Karmaşık Sayılar",
            "2. Dereceden Eşitsizlikler",
            "Parabol"
        ],
        "2. İleri Analiz (Kalkülüs)": [
            "Trigonometri",
            "Logaritma",
            "Diziler",
            "Limit",
            "Türev",
            "İntegral"
        ],
        "3. Olasılık ve İstatistik": [
            "Permütasyon ve Kombinasyon",
            "Binom ve Olasılık",
            "İstatistik"
        ]
    },
    "AYT Edebiyat": {
        "1. Temel Edebiyat Bilgisi ve Kuramsal Yaklaşım": [
            "Güzel Sanatlar ve Edebiyat İlişkisi",
            "Metinlerin Sınıflandırılması",
            "Edebi Sanatlar (Söz ve Anlam Sanatları)",
            "Edebiyat Akımları (Batı ve Türk Edebiyatındaki Etkisi)",
            "Dünya Edebiyatı (Önemli Temsilciler ve Eserler)"
        ],
        "2. Anlam, Dil Bilgisi ve Şiir Yapısı": [
            "Anlam Bilgisi (Sözcük, Cümle, Paragraf Düzeyinde)",
            "Dil Bilgisi (Ses, Yapı, Cümle Öğeleri, Anlatım Bozuklukları)",
            "Şiir Bilgisi (Nazım Birimi, Ölçü, Uyak, Redif, Tema, İmge)"
        ],
        "3. Türk Edebiyatının Dönemleri (İslamiyet Öncesi ve Sonrası)": [
            "Türk Edebiyatı Dönemleri (Genel Özellikler)",
            "İslamiyet Öncesi Türk Edebiyatı (Sözlü ve Yazılı)",
            "İslamiyet Etkisindeki Geçiş Dönemi Edebiyatı",
            "Halk Edebiyatı (Anonim, Âşık, Tekke/Dini-Tasavvufi)",
            "Divan Edebiyatı (Nazım Biçimleri ve Türleri)"
        ],
        "4. Batı Etkisindeki Edebiyat (Tanzimat'tan Cumhuriyete)": [
            "Tanzimat Dönemi Edebiyatı (1. ve 2. Kuşak)",
            "Servet-i Fünun Edebiyatı (Edebiyat-ı Cedide)",
            "Fecr-i Ati Edebiyatı",
            "Milli Edebiyat Dönemi",
            "Cumhuriyet Dönemi Edebiyatı (Şiir, Hikaye, Roman, Tiyatro)"
        ]
    },
    "AYT Tarih": {
        "1. Tarih Bilimi ve İlk Çağlar": [
            "Tarih ve Zaman (Temel Kavramlar)", "İnsanlığın İlk Dönemleri", "Orta Çağ'da Dünya"
        ],
        "2. Türk-İslam Devletleri Dönemi": [
            "İlk ve Orta Çağlarda Türk Dünyası", "İslam Medeniyetinin Doğuşu",
            "Türklerin İslamiyet'i Kabulü ve İlk Türk İslam Devletleri", "Yerleşme ve Devletleşme Sürecinde Selçuklu Türkiyesi"
        ],
        "3. Klasik Çağ Osmanlı Tarihi (Kuruluş ve Yükselme)": [
            "Beylikten Devlete Osmanlı Siyaseti", "Devletleşme Sürecinde Savaşçılar ve Askerler",
            "Beylikten Devlete Osmanlı Medeniyeti", "Dünya Gücü Osmanlı",
            "Sultan ve Osmanlı Merkez Teşkilatı", "Klasik Çağda Osmanlı Toplum Düzeni"
        ],
        "4. Avrupa ve Osmanlı'da Değişim Süreci (Gerileme ve Dağılma)": [
            "Değişen Dünya Dengeleri Karşısında Osmanlı Siyaseti", "Değişim Çağında Avrupa ve Osmanlı",
            "Uluslararası İlişkilerde Denge Stratejisi (1774-1914)", "Devrimler Çağında Değişen Devlet-Toplum İlişkileri",
            "Sermaye ve Emek", "XIX. ve XX. Yüzyılda Değişen Gündelik Hayat"
        ],
        "5. Türkiye Cumhuriyeti Tarihi": [
            "XX. Yüzyıl Başlarında Osmanlı Devleti ve Dünya", "Milli Mücadele", "Atatürkçülük ve Türk İnkılabı"
        ],
        "6. Yakın Çağda Dünya ve Türkiye": [
            "İki Savaş Arasındaki Dönemde Türkiye ve Dünya", "II. Dünya Savaşı Sürecinde Türkiye ve Dünda",
            "II. Dünya Savaşı Sonrasında Türkiye ve Dünya", "Toplumsal Devrim Çağında Dünya ve Türkiye",
            "XXI. Yüzyılın Eşiğinde Türkiye ve Dünya"
        ]
    },
    "AYT Coğrafya": {
        "1. Doğal Sistemler ve Biyocoğrafya": [
            "Ekosistem", "Biyoçeşitlilik", "Biyomlar", "Ekosistemin Unsurları", "Enerji Akışı ve Madde Döngüsü"
        ],
        "2. Beşeri Coğrafya ve Demografi": [
            "Nüfus Politikaları", "Türkiye'de Nüfus ve Yerleşme", "Göç ve Şehirleşme"
        ],
        "3. Ekonomik Coğrafya ve Türkiye Ekonomisi": [
            "Ekonomik Faaliyetler ve Doğal Kaynaklar", "Türkiye Ekonomisi",
            "Türkiye'nin Ekonomi Politikaları", "Türkiye Ekonomisinin Sektörel Dağılımı",
            "Türkiye'de Tarım", "Türkiye'de Hayvancılık", "Türkiye'de Madenler ve Enerji Kaynakları", "Türkiye'de Sanayi", "Türkiye'de Ulaşım", "Türkiye'de Ticaret ve Turizm", "Geçmişten Geleceğe Şehir ve Ekonomi", "Türkiye'nin İşlevsel Bölgeleri ve Kalkınma Projeleri", "Hizmet Sektörünün Ekonomideki Yeri"
        ],
        "4. Küresel Bağlantılar ve Jeopolitik": [
            "Küresel Ticaret", "Bölgeler ve Ülkeler", "İlk Uygarlıklar", "Kültür Bölgeleri ve Türk Kültürü", "Sanayileşme Süreci: Almanya", "Tarım ve Ekonomi İlişkisi Fransa - Somali", "Ülkeler Arası Etkileşim", "Jeopolitik Konum", "Çatışma Bölgeleri", "Küresel ve Bölgesel Örgütler"
        ],
        "5. Çevre, İklim ve Sürdürülebilirlik": [
            "Ekstrem Doğa Olayları", "Küresel İklim Değişimi", "Çevre ve Toplum", "Çevre Sorunları ve Türleri", "Madenler ve Enerji Kaynaklarının Çevreye Etkisi", "Doğal Kaynakların Sürdürülebilir Kullanımı", "Ekolojik Ayak İzi", "Doğal Çevrenin Sınırlılığı", "Çevre Politikaları", "Çevresel Örgütler", "Çevre Anlaşmaları", "Doğal Afetler"
        ]
    },
    "AYT Fizik": {
        "1. Mekanik ve Enerji": [
            "Kuvvet ve Hareket (Vektörler, Bağıl, Newton Yasaları)", "İş - Güç - Enerji (Korunum, Verim)", "Atışlar (Yatay, Eğik, Düşey)", "Basit Makineler", "Kütle Merkezi - Tork - Denge"
        ],
        "2. Elektrik ve Manyetizma": [
            "Elektrostatik (Alan, Potansiyel)", "Elektrik ve Manyetizma (Akım, Direnç, Manyetik Alan, Kuvvet, İndüksiyon)"
        ],
        "3. Basınç, Maddenin Halleri ve Termodinamik": [
            "Madde ve Özellikleri (Katı, Sıvı, Gaz)", "Basınç - Kaldırma Kuvveti", "Isı - Sıcaklık - Genleşme (Termodinamik Yasaları Temelleri)"
        ],
        "4. Titreşim ve Dalgalar": [
            "Dalgalar (Yay, Su, Ses, Deprem)", "Optik (Yansıma, Kırılma, Ayna, Mercek)", "Düzgün Çembersel Hareket", "Basit Harmonik Hareket"
        ],
        "5. Modern Fizik ve Uygulamaları": [
            "Fizik Bilimine Giriş (Temeller)", "Atom Fiziğine Giriş ve Radyoaktivite", "Modern Fizik (Özel Görelilik, Kuantum, Fotoelektrik Olay)"
        ]
    },
    "AYT Kimya": {
        "1. Temel Bilgiler ve Gazlar (TYT-AYT Kesişimi)": [
            "Kimya Bilimi, Atom ve Periyodik Sistem (TYT Temelleri)", "Kimyasal Türler Arası Etkileşimler (TYT Temelleri)", "Kimyanın Temel Kanunları ve Kimyasal Hesaplamalar", "Maddenin Halleri ve Karışımlar (TYT Temelleri)", "Asit, Baz ve Tuz (TYT Temelleri)", "Doğa ve Kimya, Kimya Her Yerde (TYT Temelleri)", "Modern Atom Teorisi (11. Sınıf Başlangıcı)", "Gazlar (İdeal Gaz Yasası, Kinetik Teori)"
        ],
        "2. Termodinamik ve Kinetik": [
            "Sıvı Çözeltiler ve Koligatif Özellikler", "Kimyasal Tepkimelerde Enerji (Entalpi)", "Kimyasal Tepkimelerde Hız (Tepkime Hızı ve Mekanizması)"
        ],
        "3. Denge Konuları": [
            "Kimyasal Tepkimelerde Denge (Denge Sabiti, Etkileyen Faktörler)", "Asit-Baz Dengesi (pH, pOH, Titrasyon)", "Çözünürlük Dengesi (Çözünürlük Çarpımı - Kçç)"
        ],
        "4. Elektrokimya ve Uygulamaları": [
            "Kimya ve Elektrik (Redoks, Elektrot, Pil Potansiyeli)", "Elektroliz ve Korozyon", "Enerji Kaynakları ve Bilimsel Gelişmeler"
        ],
        "5. Organik Kimya": [
            "Organik Kimyaya Giriş (Temel Kavramlar, Hibritleşme)", "Organik Kimya (Fonksiyonel Gruplar, Alkan, Alken, Alkin, Aromatikler)"
        ]
    },
    "AYT Biyoloji": {
        "1. İnsan Fizyolojisi (Sistemler)": [
            "Sinir Sistemi", "Endokrin Sistem ve Hormonlar", "Duyu Organları", "Destek ve Hareket Sistemi", "Sindirim Sistemi", "Dolaşım ve Bağışıklık Sistemi", "Solunum Sistemi", "Üriner Sistem (Boşaltım Sistemi)", "Üreme Sistemi ve Embriyonik Gelişim"
        ],
        "2. Moleküler Biyoloji ve Genetik": [
            "Nükleik Asitler", "Genden Proteine", "Genetik Şifre ve Protein Sentezi"
        ],
        "3. Canlılarda Enerji Dönüşümleri": [
            "Canlılık ve Enerji", "Canlılarda Enerji Dönüşümleri (ATP, Enzim)", "Fotosentez", "Kemosentez", "Hücresel Solunum"
        ],
        "4. Bitki Biyolojisi ve Ekoloji": [
            "Bitki Biyolojisi (Yapı, Taşıma, Beslenme)",
            "Bitkisel Hormonlar ve Hareketler",
            "Ekoloji ve Çevre (İleri Düzey)"
        ]
    }
}

# ------------------------------------------------------------------------------------------------------
# --- DÜZELTME: KONU YAPISI AYRIŞTIRICI FONKSİYON ---
def get_topic_list(subject):
    """Belirli bir dersin tüm alt konularını düz bir liste olarak döndürür."""
    if subject not in YKS_TOPICS:
        return []

    topic_list = []
    subject_content = YKS_TOPICS[subject]

    for category, content in subject_content.items():
        if isinstance(content, dict):
            # Yapı A: Üç seviyeli (Alt Kategori kullanıldı)
            for sub_category, topics in content.items():
                for topic in topics:
                    topic_list.append(f"{subject} | {category} | {sub_category} | {topic}")
        elif isinstance(content, list):
            # Yapı B: İki seviyeli (Alt Kategori kullanılmadı)
            for topic in content:
                topic_list.append(f"{subject} | {category} | None | {topic}")
        
    return topic_list

def count_total_topics():
    """Toplam konu sayısını hesaplar"""
    total = 0
    for subject, content in YKS_TOPICS.items():
        for category, sub_content in content.items():
            if isinstance(sub_content, dict):
                for sub_category, topics in sub_content.items():
                    total += len(topics)
            elif isinstance(sub_content, list):
                total += len(sub_content)
    return total
# --- DÜZELTME BİTİŞİ ---

# Psikolojik çalışma teknikleri
STUDY_TECHNIQUES = {
    "Feynman Tekniği": {
        "icon": "🎓",
        "description": "Karmaşık konuları basit terimlerle açıklayarak öğrenme.",
        "steps": [
            "1. Konuyu basitleştirin: Tıpkı 5 yaşındaki bir çocuğa anlatırmış gibi, konuyu en temel kavramlara indirgeyin.",
            "2. Açıklayın: Konuyu kendi cümlelerinizle bir kağıda veya sesli olarak anlatın.", 
            "3. Anlamadığınız yerleri belirleyin: Açıklama sırasında takıldığınız, emin olamadığınız noktaları not alın.",
            "4. Geri dönün ve tekrar çalışın: Bu zayıf noktaları tekrar gözden geçirin, basitleştirin ve süreci tekrarlayın."
        ],
        "benefits": "Aktif hatırlamayı teşvik eder ve konuyu ezberlemek yerine gerçekten anlamanıza yardımcı olur.",
        "learning_style": ["Görsel", "Sosyal", "İşitsel", "Yazısal"]
    },
    "Cornell Not Alma Sistemi": {
        "icon": "📝",
        "description": "Ders notlarını organize etme ve etkili tekrar yapma sistemi.",
        "steps": [
            "1. Sayfayı 3 bölüme ayırın: Ana notlar, anahtar kelimeler ve özet.",
            "2. Notlarınızı alın: Ders sırasında ana notlar bölümüne notlarınızı tutun.", 
            "3. Anahtar kelimeler belirleyin: Notlarınızı gözden geçirerek önemli kavramları ve soruları yan bölüme yazın.",
            "4. Özet çıkarın: Sayfanın altındaki bölüme konuyu 1-2 cümleyle özetleyin."
        ],
        "benefits": "Notları düzenleyerek bilgiyi sindirir ve tekrar sürecini hızlandırır.",
        "learning_style": ["Yazısal", "Görsel"]
    },
    "Aktif Hatırlama & Aralıklı Tekrar": {
        "icon": "🎯",
        "description": "Bilgiyi pasif okumak yerine beyini zorlayarak öğrenme.",
        "steps": [
            "1. Kitabı kapatın: Bir konuyu okuduktan sonra, kitaba bakmadan hatırlamaya çalışın.",
            "2. Zorlayıcı sorular sorun: 'Bu konunun temel amacı neydi?', 'Hangi formüller vardı?' gibi sorularla beyninizi zorlayın.", 
            "3. Hatalarınızı düzeltin: Hatırlayamadığınız yerleri tekrar kitaptan kontrol edin.",
            "4. Aralıklı tekrar planı oluşturun: Konuları 1 gün, 3 gün, 1 hafta, 1 ay gibi aralıklarla tekrar edin."
        ],
        "benefits": "Bilgiyi uzun süreli hafızaya daha kalıcı bir şekilde yerleştirir.",
        "learning_style": ["Kinestetik", "Bireysel", "Yazısal"]
    },
    "Pomodoro Tekniği": {
        "icon": "🍅",
        "description": "Zamanı verimli kullanarak odaklanmayı artıran bir teknik.",
        "steps": [
            "1. 25 dakikalık bir zamanlayıcı kurun.",
            "2. Sadece belirlediğiniz konuya odaklanarak çalışın.", 
            "3. Zaman dolduğunda 5 dakikalık kısa bir mola verin.",
            "4. 4. Pomodoro'dan sonra 15-30 dakikalık uzun bir mola verin."
        ],
        "benefits": "Zaman yönetimi becerisini geliştirir, tükenmişliği önler ve motivasyonu korur.",
        "learning_style": ["Odaklanma"]
    }
}

LEARNING_STYLE_DESCRIPTIONS = {
    "Görsel": {
        "title": "👁️ Görsel Öğrenme Stili",
        "intro": "Sen bilgiyi en iyi gözlerinle algılayan bir öğrencisin. Zihninde canlandırdığın resimler, grafikler ve renkler, öğrenme sürecini çok daha kolay ve kalıcı hale getirir.",
        "strengths": [
            "Harita, grafik ve şemaları kolay anlarsın.",
            "Renkli notlar ve görsellerle daha hızlı öğrenirsin.",
            "Karmaşık bilgileri zihninde görselleştirme yeteneğin güçlüdür."
        ],
        "weaknesses": [
            "Sadece dinleyerek öğrenmekte zorlanabilirsin.",
            "Ders notları dağınık olduğunda odaklanman zorlaşır."
        ],
        "advice": "Bol bol zihin haritaları (mind maps) oluştur. Konuları akış şemalarıyla özetle. Önemli yerlerin altını farklı renk kalemlerle çiz."
    },
    "İşitsel": {
        "title": "👂 İşitsel Öğrenme Stili",
        "intro": "Sen bilgiyi en iyi kulaklarınla işleyen bir öğrencisin. Sesler, ritimler ve tonlamalar öğrenme sürecinde en büyük yardımcın. Bir şeyi sesli tekrar ederek veya dinleyerek öğrenmek sana daha kolay gelir.",
        "strengths": [
            "Dersleri dinleyerek anlama yeteneğin yüksektir.",
            "Tartışmalardan ve sohbetlerden çok şey öğrenirsin.",
            "Sesli tekrar yaparak ezberleme becerin güçlüdür."
        ],
        "weaknesses": [
            "Uzun sessiz çalışma ortamları seni sıkabilir.",
            "Gürültülü ortamlarda konsantre olmakta zorlanabilirsin."
        ],
        "advice": "Konuları sesli tekrar et veya kendi kendine anlat. Dersleri ses kaydına alıp tekrar dinle. Arkadaşlarınla konuları tartış ve birbirinize anlatın."
    },
    "Yazısal": {
        "title": "✍️ Yazısal Öğrenme Stili",
        "intro": "Senin için en önemli olan şey kelimeler ve notlardır. Bir konuyu anlamak için mutlaka okumalı, not almalı ve kendi cümlelerinle yazmalısın. Yazdıkça bilgiyi sindirir ve kalıcı hale getirirsin.",
        "strengths": [
            "Not tutma, özet çıkarma ve listeleme yeteneğin güçlüdür.",
            "Okuma ve yazma aktivitelerinde verimliliğin yüksektir.",
            "Yapısal ve sıralı bilgileri daha iyi kavrarsın."
        ],
        "weaknesses": [
            "Sadece dinlemeye dayalı derslerde zorlanabilirsin.",
            "Görsel veya kinestetik öğrenenlere göre daha az yaratıcı yöntemler tercih edebilirsin."
        ],
        "advice": "Ders notlarını temize çek ve özetlerini çıkar. Her konudan sonra konuyla ilgili kısa makaleler yaz. Notlarını kartlara yazarak ezber yap."
    },
    "Kinestetik": {
        "title": "🤸 Kinestetik Öğrenme Stili",
        "intro": "Senin için öğrenme, bir hareket ve deneyim işidir. Bir şeyi en iyi yaparak, dokunarak ve tecrübe ederek öğrenirsin. Yerinde duramayan, aktif bir öğrenme tarzın vardır.",
        "strengths": [
            "Uygulamalı derslerde (laboratuvar, atölye) çok başarılı olursun.",
            "Hareket halindeyken (yürüyüş gibi) düşünme ve öğrenme becerin yüksektir.",
            "Problem çözme ve deneme yanılma yoluyla öğrenmeye yatkınsın."
        ],
        "weaknesses": [
            "Uzun süre hareketsiz oturmak seni yorar ve dikkatini dağıtır.",
            "Teorik ve soyut konuları kavramakta zorlanabilirsin."
        ],
        "advice": "Ders çalışırken ara sıra ayağa kalkıp yürü. Mola vererek kısa fiziksel aktiviteler yap. Konuları somutlaştırmak için maketler veya modeller yap. 'Aktif Hatırlama' tekniğini bolca kullan."
    }
}

# Gelişmiş Öğrenme Stili Testi
LEARNING_STYLE_TEST = [
    {
        "question": "Yeni bir konuyu öğrenmeye başlarken en çok neye dikkat edersiniz?",
        "options": {
            "A": {"text": "Diyagramlara, grafiklere ve resimlere bakarım.", "style": "Görsel"},
            "B": {"text": "Öğretmenin veya bir başkasının konuyu anlatmasını dinlerim.", "style": "İşitsel"},
            "C": {"text": "Konuyla ilgili notlar alır ve metinleri okurum.", "style": "Yazısal"},
            "D": {"text": "Konuyla ilgili uygulamalar yapar, deneyerek öğrenirim.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Sınavda bir soruyu çözerken genellikle ne yaparsınız?",
        "options": {
            "A": {"text": "Soruyu kafamda canlandırır, adımları görselleştiririm.", "style": "Görsel"},
            "B": {"text": "Soruyu veya önemli kısımlarını kendi kendime sesli olarak okurum.", "style": "İşitsel"},
            "C": {"text": "Anahtar kelimeleri ve formülleri kağıda yazarım.", "style": "Yazısal"},
            "D": {"text": "Kalemimi oynatır, el hareketleriyle problemi anlamaya çalışırım.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Bir şeyi hatırlamak için en etkili yol hangisidir?",
        "options": {
            "A": {"text": "Renkli notlar, haritalar veya şemalar oluşturmak.", "style": "Görsel"},
            "B": {"text": "Konuyu başkasına anlatmak veya sesli tekrar etmek.", "style": "İşitsel"},
            "C": {"text": "Önemli noktaların listesini yapmak veya özetini çıkarmak.", "style": "Yazısal"},
            "D": {"text": "Uygulamalı bir örnek çözmek veya bir prototip yapmak.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Ders çalışırken en çok hangi aktivite sizi motive eder?",
        "options": {
            "A": {"text": "Videonun veya animasyonun içeriğini izlemek.", "style": "Görsel"},
            "B": {"text": "Podcast veya sesli kitap dinlemek.", "style": "İşitsel"},
            "C": {"text": "Kitap veya makale okumak, alıştırma soruları çözmek.", "style": "Yazısal"},
            "D": {"text": "Laboratuvar çalışması yapmak veya bir maket hazırlamak.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Bir yol tarifini nasıl almayı tercih edersiniz?",
        "options": {
            "A": {"text": "Bir harita veya çizim görmek.", "style": "Görsel"},
            "B": {"text": "Sesli olarak adım adım dinlemek.", "style": "İşitsel"},
            "C": {"text": "Yazılı bir listeyle takip etmek.", "style": "Yazısal"},
            "D": {"text": "Birinin önümden gitmesi veya bir kere denemek.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Arkadaşınızla konuşurken neye en çok dikkat edersiniz?",
        "options": {
            "A": {"text": "Vücut diline ve yüz ifadelerine.", "style": "Görsel"},
            "B": {"text": "Ses tonuna, vurgusuna ve kelime seçimlerine.", "style": "İşitsel"},
            "C": {"text": "Ne söylediğine, kelimelerin anlamına.", "style": "Yazısal"},
            "D": {"text": "Konuşurken yaptığı jest ve mimiklere.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Sınıfta dersi takip ederken en çok ne sizi rahatsız eder?",
        "options": {
            "A": {"text": "Tahtada dağınık bir yazı veya görselin olmaması.", "style": "Görsel"},
            "B": {"text": "Sınıfın gürültülü olması veya öğretmenin sesinin duyulmaması.", "style": "İşitsel"},
            "C": {"text": "Not almamak veya kitabın elimde olmaması.", "style": "Yazısal"},
            "D": {"text": "Uzun süre yerimde oturup hareket edememek.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Yeni bir kavramı anlamak için ne yaparsınız?",
        "options": {
            "A": {"text": "O kavramla ilgili bir resim, grafik veya şema çizerim.", "style": "Görsel"},
            "B": {"text": "O kavramı sesli olarak tekrar eder veya bir şarkıyla bağdaştırırım.", "style": "İşitsel"},
            "C": {"text": "Tanımını yazar ve farklı cümlelerle ifade etmeye çalışırım.", "style": "Yazısal"},
            "D": {"text": "O kavramı somutlaştıran bir model yapmaya veya canlandırmaya çalışırım.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Boş zamanlarınızda ne yapmaktan hoşlanırsınız?",
        "options": {
            "A": {"text": "Film izlemek veya fotoğraf çekmek.", "style": "Görsel"},
            "B": {"text": "Müzik dinlemek veya arkadaşlarımla sohbet etmek.", "style": "İşitsel"},
            "C": {"text": "Kitap okumak veya blog yazmak.", "style": "Yazısal"},
            "D": {"text": "Spor yapmak veya bir enstrüman çalmak.", "style": "Kinestetik"}
        }
    },
    {
        "question": "Bir şeyi en iyi nasıl hatırlarsınız?",
        "options": {
            "A": {"text": "Zihnimde o anın resmini canlandırarak.", "style": "Görsel"},
            "B": {"text": "O anda çalan müziği veya konuşulanları hatırlayarak.", "style": "İşitsel"},
            "C": {"text": "O konu hakkında yazdığım bir notu veya metni hatırlayarak.", "style": "Yazısal"},
            "D": {"text": "O anki fiziksel hissi veya yaptığım hareketi hatırlayarak.", "style": "Kinestetik"}
        }
    }
]

# Yeni eklenen kısım - "Benim Programım" sekmesi için gerekli fonksiyonlar ve veriler
STUDY_PROGRAMS = {
    "TYT Hızlandırma Programı (30 Gün)": {
        "description": "TYT konularını hızlıca tamamlamak için yoğun program",
        "duration": 30,
        "target": "TYT",
        "daily_hours": "4-6",
        "weekly_structure": {
            "Pazartesi": ["TYT Matematik", "TYT Türkçe"],
            "Salı": ["TYT Fen Bilimleri", "TYT Sosyal Bilimler"],
            "Çarşamba": ["TYT Matematik", "TYT Türkçe"],
            "Perşembe": ["TYT Fen Bilimleri", "TYT Sosyal Bilimler"],
            "Cuma": ["Genel Tekrar", "Deneme Çözümü"],
            "Cumartesi": ["Eksik Konu Tamamlama"],
            "Pazar": ["Dinlenme", "Hafif Tekrar"]
        }
    },
    "AYT Geçiş Programı (45 Gün)": {
        "description": "TYT'si tamamlanmış öğrenciler için AYT'ye geçiş programı",
        "duration": 45,
        "target": "AYT",
        "daily_hours": "5-7",
        "prerequisite": "TYT konularının %70'ini tamamlamış olmak"
    },
    "Derece Hedefli Program (90 Gün)": {
        "description": "İlk 10k hedefleyen öğrenciler için ileri seviye program",
        "duration": 90,
        "target": "TYT+AYT",
        "daily_hours": "6-8",
        "focus": "İleri düzey soru çözümü ve zaman yönetimi"
    }
}

DAILY_PLAN_TEMPLATES = {
    "Sabah Programı": {
        "06:00-07:00": "Uyanma, kahvaltı, hazırlık",
        "07:00-09:00": "Zor ders (Matematik/Fen)",
        "09:00-09:15": "Mola",
        "09:15-11:15": "İkinci zor ders",
        "11:15-12:00": "Hafif tekrar/okuma"
    },
    "Öğlen Programı": {
        "13:00-15:00": "Yeni konu öğrenme",
        "15:00-15:30": "Öğle arası",
        "15:30-17:30": "Soru çözümü",
        "17:30-18:00": "Mola",
        "18:00-19:30": "Tekrar ve not düzenleme"
    },
    "Akşam Programı": {
        "19:30-20:30": "Araştırma/okuma",
        "20:30-22:00": "Eksik tamamlama",
        "22:00-22:30": "Gün değerlendirme",
        "22:30-23:00": "Planlama (yarınki hedefler)"
    }
}

def calculate_study_schedule(user_data, selected_program):
    """Kullanıcının mevcut durumuna göre kişiselleştirilmiş çalışma programı oluşturur"""
    program = STUDY_PROGRAMS[selected_program]
    topic_progress = json.loads(user_data.get('topic_progress', '{}') or '{}')
    
    # Eksik konuları tespit et
    incomplete_topics = {}
    for subject in YKS_TOPICS.keys():
        subject_topics = get_topic_list(subject)
        completed = 0
        for topic in subject_topics:
            net_str = topic_progress.get(topic, '0')
            try:
                net = int(float(net_str))
                if net >= 14:  # Uzman seviye
                    completed += 1
            except (ValueError, TypeError):
                continue
        
        total = len(subject_topics)
        if total > 0 and completed < total:
            incomplete_topics[subject] = {
                'completed': completed,
                'total': total,
                'percent': (completed / total) * 100
            }
    
    return {
        'program': program,
        'incomplete_topics': incomplete_topics,
        'start_date': datetime.now().strftime("%Y-%m-%d"),
        'daily_plans': generate_daily_plans(incomplete_topics, program)
    }

def generate_daily_plans(incomplete_topics, program):
    """Eksik konulara göre günlük planlar oluşturur"""
    daily_plans = {}
    
    # Öncelikli dersleri belirle (kullanıcının alanına göre)
    user_field = st.session_state.users_db[st.session_state.current_user].get('field', 'Sayısal')
    
    if user_field == "Sayısal":
        priority_subjects = ["TYT Matematik", "TYT Fizik", "TYT Kimya", "TYT Biyoloji", "AYT Matematik", "AYT Fizik", "AYT Kimya", "AYT Biyoloji"]
    elif user_field == "Eşit Ağırlık":
        priority_subjects = ["TYT Matematik", "TYT Türkçe", "AYT Matematik", "AYT Edebiyat", "AYT Coğrafya"]
    else:  # Sözel
        priority_subjects = ["TYT Türkçe", "TYT Tarih", "TYT Coğrafya", "AYT Edebiyat", "AYT Tarih", "AYT Coğrafya"]
    
    # Program süresince günlük plan oluştur
    for day in range(program['duration']):
        daily_plans[day + 1] = {
            'focus_subjects': [],
            'daily_goals': [],
            'completion_status': False
        }
    
    return daily_plans

def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def load_users_from_csv():
    """CSV dosyasından kullanıcıları yükler ve tutarlılık için tüm alanları normalize eder."""
    users = {}
    if not os.path.exists("users.csv"):
        return users
    
    with open("users.csv", mode='r', encoding='utf-8') as file:
        try:
            file.seek(0)
            sniffer = csv.Sniffer()
            has_header = sniffer.has_header(file.read(1024))
            file.seek(0)
        except csv.Error:
            has_header = False

        if has_header:
            reader = csv.DictReader(file)
            for row in reader:
                normalized_row = {field: row.get(field, '') for field in FIELDNAMES}
                users[normalized_row['username']] = normalized_row
        else:
            reader = csv.reader(file)
            for row in reader:
                if len(row) >= 2:
                    user_data = {}
                    for i, field in enumerate(FIELDNAMES):
                        if i < len(row):
                            user_data[field] = row[i]
                        else:
                            user_data[field] = ''
                    users[user_data['username']] = user_data
    return users

def update_user_in_csv(username, data_to_update):
    """CSV dosyasındaki bir kullanıcının bilgilerini güncelle"""
    rows = []
    
    if os.path.exists("users.csv"):
        with open("users.csv", mode='r', encoding='utf-8') as file:
            try:
                file.seek(0)
                sniffer = csv.Sniffer()
                has_header = sniffer.has_header(file.read(1024))
                file.seek(0)
            except csv.Error:
                has_header = False

            if has_header:
                reader = csv.DictReader(file)
                for row in reader:
                    normalized_row = {field: row.get(field, '') for field in FIELDNAMES}
                    rows.append(normalized_row)
            else:
                reader = csv.reader(file)
                for row in reader:
                    if len(row) >= 2:
                        user_data = {}
                        for i, field in enumerate(FIELDNAMES):
                            if i < len(row):
                                user_data[field] = row[i]
                            else:
                                user_data[field] = ''
                        rows.append(user_data)
        
        updated_found = False
        for i, row in enumerate(rows):
            if row['username'] == username:
                for key, value in data_to_update.items():
                    row[key] = value
                rows[i] = row
                updated_found = True
                break
        
        if not updated_found:
            new_row = {field: st.session_state.users_db.get(username, {}).get(field, '') for field in FIELDNAMES}
            new_row.update(data_to_update)
            rows.append(new_row)

    with open("users.csv", mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

def login_user(username, password):
    """Kullanıcı girişi"""
    users_db = load_users_from_csv()
    user_data = users_db.get(username)
    if user_data and user_data["password"] == password:
        st.session_state.current_user = username
        st.session_state.users_db = users_db
        return True
    return False

def get_user_data():
    """Giriş yapan kullanıcının verilerini getir"""
    if st.session_state.current_user:
        return st.session_state.users_db.get(st.session_state.current_user, {})
    return None

def calculate_level(net):
    """Net sayısına göre seviye hesapla"""
    if net <= 5: return "🔴 Zayıf Seviye (0-5 net)"
    elif net <= 8: return "🟠 Temel Seviye (5-8 net)"
    elif net <= 14: return "🟡 Orta Seviye (8-14 net)"
    elif net <= 18: return "🟢 İyi Seviye (14-18 net)"
    else: return "🔵 Uzman Seviye (18-20 net)"

def calculate_subject_progress(user_data):
    """Ders bazında ilerlemeyi hesapla"""
    progress_data = {}
    topic_progress = json.loads(user_data.get('topic_progress', '{}') or '{}')
    
    for subject, topics in YKS_TOPICS.items():
        total_topics = 0
        completed_topics = 0
        
        for main_topic, sub_topics_dict in topics.items():
            if isinstance(sub_topics_dict, dict):
                for sub_topic, details in sub_topics_dict.items():
                    total_topics += len(details)
                    for detail in details:
                        topic_key = f"{subject} | {main_topic} | {sub_topic} | {detail}"
                        net_str = topic_progress.get(topic_key, '0')
                        try:
                            net = int(float(net_str))
                            if net >= 14:
                                completed_topics += 1
                        except (ValueError, TypeError):
                            continue
            elif isinstance(sub_topics_dict, list):
                total_topics += len(sub_topics_dict)
                for detail in sub_topics_dict:
                    topic_key = f"{subject} | {main_topic} | None | {detail}"
                    net_str = topic_progress.get(topic_key, '0')
                    try:
                        net = int(float(net_str))
                        if net >= 14:
                            completed_topics += 1
                    except (ValueError, TypeError):
                        continue
                        
        if total_topics > 0:
            progress_percent = (completed_topics / total_topics * 100)
            progress_data[subject] = {
                'completed': completed_topics,
                'total': total_topics,
                'percent': round(progress_percent, 1)
            }
        else:
            progress_data[subject] = {'completed': 0, 'total': 0, 'percent': 0}
            
    return progress_data

def determine_learning_style(answers):
    """Öğrenme stilini belirle ve yüzdelik puanları hesapla"""
    style_scores = {"Görsel": 0, "İşitsel": 0, "Yazısal": 0, "Kinestetik": 0}
    for i, answer in enumerate(answers):
        selected_style = LEARNING_STYLE_TEST[i]["options"][answer]["style"]
        style_scores[selected_style] += 1
        
    total_score = sum(style_scores.values())
    if total_score == 0:
        return {}, ""
        
    style_percentages = {style: round((score / total_score) * 100, 1) for style, score in style_scores.items()}
    dominant_style = max(style_percentages, key=style_percentages.get)
    
    return style_percentages, dominant_style

def get_recommended_techniques(style_scores):
    """Öğrenme stillerine göre en uygun çalışma tekniklerini önerir"""
    dominant_styles = [style for style, score in style_scores.items() if score > 5]
    
    recommended_techniques = {}
    for technique_name, info in STUDY_TECHNIQUES.items():
        match_count = sum(1 for style in info['learning_style'] if style in dominant_styles)
        if match_count > 0:
            recommended_techniques[technique_name] = match_count
            
    sorted_techniques = sorted(recommended_techniques.keys(), key=lambda k: recommended_techniques[k], reverse=True)
    
    return sorted_techniques[:4]

def display_progress_summary(user_data, progress_data):
    """Ana sayfada ilerleme özeti gösterir"""
    
    overall_progress = calculate_subject_progress(user_data)
    total_completed = sum(data['completed'] for data in overall_progress.values())
    total_topics = count_total_topics()
    overall_percent = (total_completed / total_topics * 100) if total_topics > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("✅ Tamamlanan Konular", f"{total_completed}/{total_topics}")
    
    with col2:
        st.metric("📚 Toplam Ders", len(progress_data))
    
    with col3:
        avg_per_subject = sum(data['percent'] for data in progress_data.values()) / len(progress_data) if progress_data else 0
        st.metric("📈 Ders Ortalaması", f"%{avg_per_subject:.1f}")
    with col4:
        st.metric("🎯 Hedef Bölüm", user_data.get('target_department', 'Belirlenmedi'), delta_color="off")      
    
    st.markdown("---")
    
    st.subheader("📈 Ders Bazında İlerleme")
    
    if progress_data:
        for subject, data in progress_data.items():
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.write(f"**{subject}**")
                st.progress(data['percent'] / 100)
            with col_b:
                st.write(f"{data['completed']}/{data['total']} konu")
                st.write(f"%{data['percent']:.1f}")
        
        st.markdown("---")
    
    else:
        st.info("Henüz ilerleme verisi bulunmuyor. Konu Takip sekmesinden ilerlemenizi kaydedin.")

def main():
    if 'users_db' not in st.session_state:
        st.session_state.users_db = load_users_from_csv()
    
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    
    if st.session_state.current_user is None:
        st.markdown(get_custom_css("Varsayılan"), unsafe_allow_html=True)
        st.markdown('<div class="main-header"><h1>🎯 YKS Takip Sistemi</h1><p>Hedefine Bilimsel Yaklaşım</p></div>', unsafe_allow_html=True)
        
        st.subheader("🔐 Giriş Yap")
        username = st.text_input("Kullanıcı Adı")
        password = st.text_input("Şifre", type="password")
        
        if st.button("Giriş Yap", type="primary", use_container_width=True):
            if login_user(username, password):
                st.success("Giriş başarılı!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Hatalı kullanıcı adı veya şifre!")
    
    else:
        user_data = get_user_data()
        
        profile_complete = user_data.get('name') and user_data.get('tyt_avg_net')
        learning_style_complete = user_data.get('learning_style')
        
        if not profile_complete:
            st.markdown(get_custom_css("Varsayılan"), unsafe_allow_html=True)
            st.markdown('<div class="main-header"><h1>📝 Profil Bilgilerinizi Tamamlayın</h1><p>Sistemi size özel hale getirmek için bu bilgileri doldurmalısınız</p></div>', unsafe_allow_html=True)
            
            st.subheader("Öğrenci Bilgileri")
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Adınız", key="name_input")
                surname = st.text_input("Soyadınız", key="surname_input")
                grade = st.selectbox("Sınıfınız", ["11. Sınıf", "12. Sınıf", "Mezun"], key="grade_input")
                field = st.selectbox("Alanınız", ["Sayısal", "Sözel", "Eşit Ağırlık"], key="field_input")
                target = st.selectbox("Hedef Bölümünüz", list(BACKGROUND_STYLES.keys())[:-1], key="target_input")
            
            with col2:
                st.subheader("📊 Net Bilgileri")
                st.write("**TYT Netler**")
                tyt_last = st.number_input("Son TYT Neti", min_value=0.0, max_value=120.0, step=0.25, key="tyt_last_input")
                tyt_avg = st.number_input("Genel TYT Ortalaması", min_value=0.0, max_value=120.0, step=0.25, key="tyt_avg_input")
                
                st.write("**AYT Netler**")
                ayt_last = st.number_input("Son AYT Neti", min_value=0.0, max_value=80.0, step=0.25, key="ayt_last_input")
                ayt_avg = st.number_input("Genel AYT Ortalaması", min_value=0.0, max_value=80.0, step=0.25, key="ayt_avg_input")
            
            if st.button("💾 Bilgileri Kaydet", type="primary", use_container_width=True):
                if name and surname and target and tyt_last is not None and tyt_avg is not None and ayt_last is not None and ayt_avg is not None:
                    update_user_in_csv(st.session_state.current_user, {
                        'name': name,
                        'surname': surname,
                        'grade': grade,
                        'field': field,
                        'target_department': target,
                        'tyt_last_net': str(tyt_last),
                        'tyt_avg_net': str(tyt_avg),
                        'ayt_last_net': str(ayt_last),
                        'ayt_avg_net': str(ayt_avg)
                    })
                    st.session_state.users_db = load_users_from_csv()
                    st.success("🎉 Bilgileriniz başarıyla kaydedildi! Şimdi öğrenme stilinizi belirleyelim.")
                    time.sleep(2)
                    st.rerun()
                else:
                    st.error("⚠️ Lütfen tüm alanları doldurun!")
        
        elif not learning_style_complete:
            st.markdown(get_custom_css("Varsayılan"), unsafe_allow_html=True)
            st.markdown('<div class="main-header"><h1>🧠 Öğrenme Stili Testi</h1><p>Sana özel çalışma programı için son adım!</p></div>', unsafe_allow_html=True)
            
            st.markdown('<div class="psychology-test">', unsafe_allow_html=True)
            st.subheader("🎯 Öğrenme Stilinizi Keşfedin")
            st.write("Aşağıdaki soruları cevaplayarak öğrenme stilinizi belirleyelim:")
            
            answers = []
            for i, question_data in enumerate(LEARNING_STYLE_TEST, 1):
                st.write(f"**{i}. {question_data['question']}**")
                answer = st.radio(
                    f"Soru {i}",
                    list(question_data['options'].keys()),
                    format_func=lambda x: f"{x}: {question_data['options'][x]['text']}",
                    key=f"q_{i}"
                )
                answers.append(answer)
            
            if st.button("🪄 Sonucu Gör ve Devam Et", type="primary"):
                style_percentages, dominant_style = determine_learning_style(answers)
                
                update_user_in_csv(st.session_state.current_user, {
                    'learning_style': dominant_style,
                    'learning_style_scores': json.dumps(style_percentages)
                })
                st.session_state.users_db = load_users_from_csv() 
                
                st.success(f"🎉 Öğrenme Stiliniz: **{dominant_style}** (%{style_percentages[dominant_style]})")
                st.info("Profiliniz artık tamamlandı! Uygulamaya yönlendiriliyorsunuz.")
                
                st.balloons()
                time.sleep(3)
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        else:
            target_dept = user_data.get('target_department', 'Varsayılan')
            
            st.markdown(get_custom_css(target_dept), unsafe_allow_html=True)
            
            progress_data = calculate_subject_progress(user_data)
            
            with st.sidebar:
                bg_style = BACKGROUND_STYLES.get(target_dept, BACKGROUND_STYLES["Varsayılan"])
                st.markdown(f"### {bg_style['icon']} Hoş geldin, {user_data.get('name', 'Öğrenci')}!")
                st.markdown(f"**🎯 Hedef:** {user_data.get('target_department', 'Belirlenmedi')}")
                st.markdown(f"**📊 Alan:** {user_data.get('field', 'Belirlenmedi')}")
                st.markdown(f"**🏫 Sınıf:** {user_data.get('grade', 'Belirlenmedi')}")
                st.markdown("---")
                st.markdown("**📈 Net Durumu**")
                st.markdown(f"TYT Son: {user_data.get('tyt_last_net', 'Belirlenmedi')}")
                st.markdown(f"TYT Ort: {user_data.get('tyt_avg_net', 'Belirlenmedi')}")
                st.markdown(f"AYT Son: {user_data.get('ayt_last_net', 'Belirlenmedi')}")
                st.markdown(f"AYT Ort: {user_data.get('ayt_avg_net', 'Belirlenmedi')}")
                
                st.markdown("---")
                st.markdown("**🧠 Öğrenme Stili Dağılımı**")
                style_scores_str = user_data.get('learning_style_scores', None)
                if style_scores_str:
                    try:
                        style_scores = json.loads(style_scores_str.replace("'", "\""))
                        sorted_styles = sorted(style_scores.items(), key=lambda item: item[1], reverse=True)
                        for style, score in sorted_styles:
                            if score > 0:
                                st.write(f"- {style}: %{score:.1f}")
                    except json.JSONDecodeError:
                        st.write("Veri Hatası")
                else:
                    st.write("Henüz belirlenmedi.")
                
                total_completed = sum(data['completed'] for data in progress_data.values())
                total_topics = count_total_topics()
                genel_ilerleme = (total_completed / total_topics * 100) if total_topics > 0 else 0
                    
                st.markdown("---")
                st.metric("📈 Genel İlerleme", f"%{genel_ilerleme:.1f}")
                st.metric("✅ Tamamlanan", f"{total_completed}/{total_topics}")
                
                if st.button("🚪 Çıkış Yap", use_container_width=True):
                    st.session_state.current_user = None
                    st.rerun()
            
            page = st.sidebar.selectbox("🌐 Sayfa Seçin", 
                                      ["🏠 Ana Sayfa", "📚 Konu Takip", "⚙️ Benim Programım","🧠 Çalışma Teknikleri", "🧠 Psikolojim","🔬Detaylı Deneme Analiz Takibi","📊 İstatistikler"])
            
            if page == "🏠 Ana Sayfa":
                bg_style = BACKGROUND_STYLES.get(target_dept, BACKGROUND_STYLES["Varsayılan"])
                st.markdown(f'<div class="main-header"><h1>{bg_style["icon"]} {user_data["target_department"]} Yolculuğunuz</h1><p>Hedefinize doğru emin adımlarla ilerleyin</p></div>', unsafe_allow_html=True)
                
                display_progress_summary(user_data, progress_data)
                
                st.subheader("📈 Hız Göstergesi İlerleme")
                
                important_subjects = []
                if user_data.get('field') == "Sayısal":
                    important_subjects = ["TYT Türkçe", "TYT Matematik", "TYT Geometri", "TYT Fizik", "TYT Kimya", "TYT Biyoloji", "AYT Matematik", "AYT Fizik", "AYT Kimya", "AYT Biyoloji"]
                elif user_data.get('field') == "Eşit Ağırlık":
                    important_subjects = ["TYT Türkçe", "TYT Matematik", "TYT Geometri", "TYT Tarih", "TYT Coğrafya", "AYT Matematik", "AYT Edebiyat", "AYT Tarih", "AYT Coğrafya"]
                elif user_data.get('field') == "Sözel":
                    important_subjects = ["TYT Türkçe", "TYT Tarih", "TYT Coğrafya", "TYT Felsefe", "AYT Edebiyat", "AYT Tarih", "AYT Coğrafya"]
                
                display_subjects = [s for s in important_subjects if s in progress_data]

                subject_icons = {
                    "TYT Türkçe": "📚", "TYT Matematik": "🔢", "TYT Geometri": "📐",
                    "TYT Tarih": "🏛️", "TYT Coğrafya": "🌍", "TYT Felsefe": "💭", "TYT Din Kültürü": "🕌",
                    "TYT Fizik": "⚡", "TYT Kimya": "🧪", "TYT Biyoloji": "🧬",
                    "AYT Matematik": "🧮", "AYT Fizik": "⚛️", "AYT Kimya": "🔬", "AYT Biyoloji": "🔭",
                    "AYT Edebiyat": "📜", "AYT Tarih": "📖", "AYT Coğrafya": "🗺️"
                }
                
                if display_subjects:
                    cols = st.columns(min(len(display_subjects), 4))  # Maksimum 4 sütun
                    for i, subject in enumerate(display_subjects):
                        if subject in progress_data:
                            percent = progress_data[subject]["percent"]
                            subject_name_short = subject.replace("TYT ", "").replace("AYT ", "")
                            with cols[i % len(cols)]:
                                fig = go.Figure(go.Indicator(
                                    mode = "gauge+number",
                                    value = percent,
                                    domain = {'x': [0, 1], 'y': [0, 1]},
                                    title = {'text': f"{subject_icons.get(subject, '📖')} {subject_name_short}"},
                                    gauge = {
                                        'axis': {'range': [None, 100]},
                                        'bar': {'color': "#654ea3"},
                                        'steps': [
                                            {'range': [0, 33], 'color': "#ff6b6b"},
                                            {'range': [33, 66], 'color': "#ffd166"},
                                            {'range': [66, 100], 'color': "#06d6a0"}
                                        ]
                                    }
                                ))
                                fig.update_layout(height=200, margin=dict(l=10, r=10, t=50, b=10))
                                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("---")
                st.subheader("📋 Son Aktivite Özeti")
                recent_activities = [
                    {"ders": "TYT Matematik", "konu": "Problemler", "tarih": "Bugün", "durum": "Tamamlandı"},
                    {"ders": "AYT Fizik", "konu": "Elektrik", "tarih": "Dün", "durum": "Devam Ediyor"},
                    {"ders": "TYT Türkçe", "konu": "Paragraf", "tarih": "2 gün önce", "durum": "Tamamlandı"}
                ]
                for activity in recent_activities:
                    with st.container():
                        col1, col2, col3 = st.columns([3, 2, 1])
                        with col1:
                            st.write(f"**{activity['ders']}** - {activity['konu']}")
                        with col2:
                            st.write(activity['tarih'])
                        with col3:
                            if activity['durum'] == "Tamamlandı": st.success("✅")
                            else: st.info("⏳")

            elif page == "📚 Konu Takip":
                st.markdown(f'<div class="main-header"><h1>📚 Konu Takip Sistemi</h1><p>Her konuda ustalaşın</p></div>', unsafe_allow_html=True)
                
                user_field = user_data.get('field', 'Belirlenmedi')
                
                if user_field == "Sayısal":
                    available_subjects = ["TYT Türkçe", "TYT Matematik", "TYT Geometri", "TYT Fizik", "TYT Kimya", "TYT Biyoloji", "AYT Matematik", "AYT Fizik", "AYT Kimya", "AYT Biyoloji"]
                elif user_field == "Eşit Ağırlık":
                    available_subjects = ["TYT Türkçe", "TYT Matematik", "TYT Geometri", "TYT Tarih", "TYT Coğrafya", "AYT Matematik", "AYT Edebiyat", "AYT Tarih", "AYT Coğrafya"]
                elif user_field == "Sözel":
                    available_subjects = ["TYT Türkçe", "TYT Tarih", "TYT Coğrafya", "TYT Felsefe", "TYT Din Kültürü", "AYT Edebiyat", "AYT Tarih", "AYT Coğrafya"]
                else:
                    available_subjects = list(YKS_TOPICS.keys())
                
                selected_subject = st.selectbox("📖 Ders Seçin", available_subjects)

                if selected_subject and selected_subject in YKS_TOPICS:
                    st.subheader(f"{selected_subject} Konuları")
                    
                    topic_progress = json.loads(user_data.get('topic_progress', '{}') or '{}')
                    
                    for main_topic, sub_topics in YKS_TOPICS[selected_subject].items():
                        with st.expander(f"📂 {main_topic}", expanded=False):
                            if isinstance(sub_topics, dict):
                                for sub_topic, details in sub_topics.items():
                                    st.write(f"**📋 {sub_topic}**")
                                    for detail in details:
                                        topic_key = f"{selected_subject} | {main_topic} | {sub_topic} | {detail}"
                                        col1, col2, col3 = st.columns([3, 2, 1])
                                        with col1:
                                            st.write(f"• {detail}")
                                        with col2:
                                            current_net = topic_progress.get(topic_key, '0')
                                            try:
                                                current_net_int = int(float(current_net))
                                            except (ValueError, TypeError):
                                                current_net_int = 0
                                            new_net = st.slider(f"Net ({detail})", 0, 20, current_net_int, key=topic_key, label_visibility="collapsed")
                                        with col3:
                                            level = calculate_level(new_net)
                                            st.write(level)
                                        if str(new_net) != current_net:
                                            topic_progress[topic_key] = str(new_net)
                                            update_user_in_csv(st.session_state.current_user, {'topic_progress': json.dumps(topic_progress)})
                                            st.session_state.users_db = load_users_from_csv()
                                            st.success(f"✅ {detail} neti güncellendi: {new_net}")
                            elif isinstance(sub_topics, list):
                                for detail in sub_topics:
                                    topic_key = f"{selected_subject} | {main_topic} | None | {detail}"
                                    col1, col2, col3 = st.columns([3, 2, 1])
                                    with col1:
                                        st.write(f"• {detail}")
                                    with col2:
                                        current_net = topic_progress.get(topic_key, '0')
                                        try:
                                            current_net_int = int(float(current_net))
                                        except (ValueError, TypeError):
                                            current_net_int = 0
                                        new_net = st.slider(f"Net ({detail})", 0, 20, current_net_int, key=topic_key, label_visibility="collapsed")
                                    with col3:
                                        level = calculate_level(new_net)
                                        st.write(level)
                                    if str(new_net) != current_net:
                                        topic_progress[topic_key] = str(new_net)
                                        update_user_in_csv(st.session_state.current_user, {'topic_progress': json.dumps(topic_progress)})
                                        st.session_state.users_db = load_users_from_csv()
                                        st.success(f"✅ {detail} neti güncellendi: {new_net}")

            elif page == "⚙️ Benim Programım":
                st.markdown(f'<div class="main-header"><h1>⚙️ Benim Programım</h1><p>Derece öğrencisi disipliniyle çalışın</p></div>', unsafe_allow_html=True)
                
                user_data = get_user_data()
                
                # Program seçimi
                st.subheader("🎯 Çalışma Programını Seçin")
                selected_program = st.selectbox(
                    "Size uygun programı seçin:",
                    list(STUDY_PROGRAMS.keys()),
                    format_func=lambda x: f"{x} - {STUDY_PROGRAMS[x]['description']}"
                )
                
                program_info = STUDY_PROGRAMS[selected_program]
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("📅 Program Süresi", f"{program_info['duration']} gün")
                with col2:
                    st.metric("⏰ Günlük Çalışma", f"{program_info['daily_hours']} saat")
                with col3:
                    st.metric("🎯 Hedef", program_info['target'])
                
                if st.button("🚀 Programı Başlat", type="primary", use_container_width=True):
                    study_plan = calculate_study_schedule(user_data, selected_program)
                    st.session_state.current_study_plan = study_plan
                    st.success(f"🎉 {selected_program} başlatıldı! {program_info['duration']} gün boyunca bu programı takip edeceksiniz.")
                
                # Günlük planlama
                st.markdown("---")
                st.subheader("📝 Günlük Çalışma Planı")
                
                # Günlük zaman çizelgesi
                st.write("**⏰ Örnek Günlük Zaman Çizelgesi**")
                selected_schedule = st.selectbox("Program tipi seçin:", list(DAILY_PLAN_TEMPLATES.keys()))
                
                for time_slot, activity in DAILY_PLAN_TEMPLATES[selected_schedule].items():
                    col1, col2 = st.columns([1, 3])
                    with col1:
                        st.write(f"**{time_slot}**")
                    with col2:
                        st.write(activity)
                
                # Haftalık hedef belirleme
                st.markdown("---")
                st.subheader("🎯 Haftalık Hedefler")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    weekly_goal_subjects = st.number_input("Haftalık ders sayısı", min_value=1, max_value=10, value=4)
                with col2:
                    weekly_goal_topics = st.number_input("Haftalık konu sayısı", min_value=1, max_value=20, value=8)
                with col3:
                    weekly_goal_hours = st.number_input("Haftalık çalışma saati", min_value=10, max_value=50, value=25)
                
                if st.button("💾 Haftalık Hedefleri Kaydet", use_container_width=True):
                    st.success("Hedefler kaydedildi! Bu hafta bu hedeflere ulaşmaya odaklanın.")
                
                # Aylık ilerleme takibi
                st.markdown("---")
                st.subheader("📈 Aylık İlerleme Takibi")
                
                # Basit bir ilerleme grafiği
                months = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran"]
                progress_data = {
                    'Ay': months,
                    'Tamamlanan Konu': [15, 28, 42, 35, 50, 65],
                    'Çalışılan Saat': [120, 135, 150, 140, 160, 180],
                    'Deneme Net Ort.': [45.2, 48.7, 52.1, 55.3, 58.9, 62.4]
                }
                
                progress_df = pd.DataFrame(progress_data)
                fig = px.line(progress_df, x='Ay', y=['Tamamlanan Konu', 'Çalışılan Saat', 'Deneme Net Ort.'], 
                             title='Aylık İlerleme Grafiği', markers=True)
                st.plotly_chart(fig, use_container_width=True)
                
                # Motivasyon ve hatırlatıcılar
                st.markdown("---")
                st.subheader("💫 Motivasyon ve Hatırlatıcılar")
                
                motivation_tips = [
                    "🔹 Her gün aynı saatte çalışmaya başlayarak rutin oluşturun",
                    "🔹 Büyük hedefleri küçük parçalara bölün",
                    "🔹 Her tamamlanan konu için kendinizi ödüllendirin",
                    "🔹 Düzenli molalar vererek zihninizi taze tutun",
                    "🔹 Haftada bir genel tekrar yapın",
                    "🔹 Uyku düzeninize dikkat edin",
                    "🔹 Spor yaparak stres atın"
                ]
                
                for tip in motivation_tips:
                    st.write(tip)
                
                # Çalışma istatistikleri
                st.markdown("---")
                st.subheader("📊 Çalışma İstatistikleri")
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("🔥 Bugünkü Çalışma", "3.5 saat")
                with col2:
                    st.metric("✅ Bu Hafta Tamamlanan", "12 konu")
                with col3:
                    st.metric("🎯 Bu Ayki Hedef", "45 konu")
                with col4:
                    st.metric("📈 İlerleme Oranı", "%68")
                
                # Anlık geri bildirim
                st.markdown("---")
                st.subheader("💡 Anlık Geri Bildirim")
                
                feedback_options = {
                    "Çok verimli geçti": "🟢",
                    "Normal verimlilikte": "🟡", 
                    "Düşük verimlilik": "🔴",
                    "Planı revize etmem gerek": "🔵"
                }
                
                st.write("Bugünkü çalışmanızı nasıl değerlendiriyorsunuz?")
                selected_feedback = st.radio("Geri bildirim:", list(feedback_options.keys()))
                
                if st.button("📤 Geri Bildirimi Gönder", use_container_width=True):
                    st.success("Geri bildiriminiz kaydedildi! Programınız bu geri bildirime göre optimize edilecek.")

            elif page == "🧠 Çalışma Teknikleri":
                st.markdown(f'<div class="main-header"><h1>🧠 Çalışma Teknikleri</h1><p>Öğrenme stilinize uygun yöntemler</p></div>', unsafe_allow_html=True)
                
                st.subheader("📚 Tüm Çalışma Teknikleri")
                
                cols = st.columns(2)
                technique_list = list(STUDY_TECHNIQUES.items())
                
                for i, (technique, info) in enumerate(technique_list):
                    with cols[i % 2]:
                        with st.container():
                            st.markdown(f"### {info['icon']} {technique}")
                            st.write(info['description'])
                            st.write("**Uygun Stiller:** " + ", ".join(info['learning_style']))
                            
                            with st.expander("Detaylı İncele"):
                                st.write("**Adımlar:**")
                                for j, step in enumerate(info['steps'], 1):
                                    st.write(f"- {step}")
            
            elif page == "🧠 Psikolojim":
                st.markdown(f'<div class="main-header"><h1>🧠 Kişisel Gelişim ve Çalışma Bilimi</h1><p>Kendini tanıyarak hedefine ilerle</p></div>', unsafe_allow_html=True)
                style_scores_str = user_data.get('learning_style_scores', None)
                if style_scores_str:
                    try:
                        style_scores = json.loads(style_scores_str.replace("'", "\""))
                        dominant_style = user_data.get('learning_style')
                        
                        st.subheader("📊 Öğrenme Stili Analizi")
                        st.write("Aşağıdaki grafik, öğrenme stillerinizin yüzdelik dağılımını göstermektedir:")
                        
                        styles_df = pd.DataFrame(list(style_scores.items()), columns=['Öğrenme Stili', 'Yüzde'])
                        fig = px.pie(styles_df, values='Yüzde', names='Öğrenme Stili', title='Öğrenme Stili Dağılımınız')
                        st.plotly_chart(fig, use_container_width=True)
                        
                        st.markdown("---")
                        
                        st.subheader(f"✨ Öğrenme Psikoloğundan Tavsiyeler")
                        st.write("Test sonuçlarına göre en baskın öğrenme stilin **" + dominant_style + "** olarak belirlendi.")
                        st.markdown(f'<div class="psychology-card"><h3>{LEARNING_STYLE_DESCRIPTIONS[dominant_style]["title"]}</h3>'
                                    f'<p>{LEARNING_STYLE_DESCRIPTIONS[dominant_style]["intro"]}</p>'
                                    '<h4>Güçlü Yönlerin:</h4>'
                                    f'<ul>{"".join([f"<li>{s}</li>" for s in LEARNING_STYLE_DESCRIPTIONS[dominant_style]["strengths"]])}</ul>'
                                    '<h4>Zayıf Yönlerin:</h4>'
                                    f'<ul>{"".join([f"<li>{s}</li>" for s in LEARNING_STYLE_DESCRIPTIONS[dominant_style]["weaknesses"]])}</ul>'
                                    '<h4>Akademik Gelişim Önerileri:</h4>'
                                    f'<p>{LEARNING_STYLE_DESCRIPTIONS[dominant_style]["advice"]}</p>'
                                    '</div>', unsafe_allow_html=True)
                        
                        st.markdown("---")
                        st.subheader("💡 Size Özel Çalışma Teknikleri")
                        st.write("Bu teknikler, baskın öğrenme stilinizi en verimli şekilde kullanmanıza yardımcı olacaktır. Bu teknikleri rutininizin bir parçası haline getirmeyi deneyin.")
                        
                        recommended_techniques = get_recommended_techniques(style_scores)
                        
                        for technique_name in recommended_techniques:
                            info = STUDY_TECHNIQUES[technique_name]
                            with st.expander(f"✨ {technique_name}", expanded=True):
                                st.write(f"**{info['description']}**")
                                st.write("**Nasıl Uygulanır?**")
                                for step in info['steps']:
                                    st.write(f"{info['icon']} {step}")
                                st.write(f"**Faydaları:** {info['benefits']}")
                    except json.JSONDecodeError:
                        st.error("Öğrenme stili verisi okunurken bir hata oluştu. Lütfen testi yeniden yapmayı deneyin.")
                else:
                    st.info("Bu sayfaya erişim için önce **'Öğrenme Stili Testi'** sayfasından testi tamamlamanız gerekmektedir.")
                    
            elif page == "🔬Detaylı Deneme Analiz Takibi":
                st.markdown(f'<div class="main-header"><h1>🔬Detaylı Deneme Analiz Takibi</h1><p>Sınav performansınızı bilimsel analiz edin</p></div>', unsafe_allow_html=True)

                # Eğer global olarak daha önce tanımlanmadıysa ders soru sayılarını tanımla
                if 'SUBJECT_MAX_QUESTIONS' not in globals():
                    SUBJECT_MAX_QUESTIONS = {
                        "TYT Türkçe": 40, "TYT Matematik": 40, "TYT Geometri": 40,
                        "TYT Tarih": 5, "TYT Coğrafya": 5, "TYT Felsefe": 5, "TYT Din Kültürü": 5,
                        "TYT Fizik": 7, "TYT Kimya": 7, "TYT Biyoloji": 6,
                        "AYT Matematik": 40, "AYT Fizik": 14, "AYT Kimya": 13, "AYT Biyoloji": 13,
                        "AYT Edebiyat": 40, "AYT Tarih": 40, "AYT Coğrafya": 40
                    }

                # Kullanıcının deneme verilerini yükle
                deneme_data_str = user_data.get('deneme_analizleri', '[]')
                try:
                    deneme_kayitlari = json.loads(deneme_data_str) if deneme_data_str else []
                except Exception:
                    deneme_kayitlari = []

                # Yeni deneme ekleme (manuel toplam_net alanını koruyoruz)
                with st.expander("➕ Yeni Deneme Ekle", expanded=True):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        deneme_adi = st.text_input("Deneme Adı", placeholder="Örn: 2024 TYT Denemesi #1", key="deneme_adi")
                        deneme_tarihi = st.date_input("Deneme Tarihi", key="deneme_tarihi")
                    with col2:
                        deneme_turu = st.selectbox("Deneme Türü", ["TYT", "AYT", "TYT-AYT"], key="deneme_turu")
                        # Eski arayüzde olan toplam_net alanını bırakıyoruz (kullanıcı manuel girebilir)
                        toplam_net_input = st.number_input("Toplam Net (manuel, istersen bırak)", min_value=0.0, max_value=200.0, step=0.25, key="toplam_net")
                    with col3:
                        toplam_dogru = st.number_input("Toplam Doğru", min_value=0, max_value=200, step=1, key="toplam_dogru")
                        toplam_yanlis = st.number_input("Toplam Yanlış", min_value=0, max_value=200, step=1, key="toplam_yanlis")

                # Ders bazlı net bilgileri (her dersin max'ını SUBJECT_MAX_QUESTIONS ile kontrol et)
                st.subheader("📝 Ders Bazlı Net Dağılımı")
                ders_netleri = {}

                if deneme_turu in ("TYT", "TYT-AYT"):
                    tyt_dersler = ["TYT Türkçe", "TYT Matematik", "TYT Geometri",
                                   "TYT Fizik", "TYT Kimya", "TYT Biyoloji",
                                   "TYT Tarih", "TYT Coğrafya", "TYT Felsefe", "TYT Din Kültürü"]
                    cols = st.columns(2)
                    for i, ders in enumerate(tyt_dersler):
                        with cols[i % 2]:
                            max_val = SUBJECT_MAX_QUESTIONS.get(ders, 20)
                            ders_netleri[ders] = st.number_input(
                                f"{ders} Net",
                                min_value=0.0,
                                max_value=float(max_val),
                                step=0.25,
                                key=f"tyt_{ders}"
                            )

                if deneme_turu in ("AYT", "TYT-AYT"):
                    ayt_dersler = ["AYT Matematik", "AYT Fizik", "AYT Kimya", "AYT Biyoloji", "AYT Edebiyat", "AYT Tarih", "AYT Coğrafya"]
                    cols = st.columns(2)
                    for i, ders in enumerate(ayt_dersler):
                        with cols[i % 2]:
                            max_val = SUBJECT_MAX_QUESTIONS.get(ders, 20)
                            ders_netleri[ders] = st.number_input(
                                f"{ders} Net",
                                min_value=0.0,
                                max_value=float(max_val),
                                step=0.25,
                                key=f"ayt_{ders}"
                            )

                # Yanlış analizi (eski key'leri koruyoruz: f"{ders}_{neden}" -> böylece önceki kayıtlara bağlılık bozulmaz)
                st.subheader("🔍 Yanlış Analizi")
                yanlis_nedenleri = {
                    "Bilgi Eksikliği": "Konuyu tam olarak öğrenmemiş olmak",
                    "Dikkatsizlik": "Soruyu yanlış okuma veya işlem hatası",
                    "Zaman Yetmedi": "Süreyi iyi kullanamama",
                    "Yorum Hatası": "Sorunun mantığını anlayamama",
                    "Şans Eseri Doğru": "Tahminle doğru cevabı bulma",
                    "Kodlama Hatası": "İşaretleme hatası"
                }

                yanlis_analiz = {}
                for ders, net in ders_netleri.items():
                    subject_max = SUBJECT_MAX_QUESTIONS.get(ders, 20)
                    if float(net) < float(subject_max) * 0.75:
                        with st.expander(f"❌ {ders} - Yanlış Analizi"):
                            st.write(f"Bu derste {float(subject_max) - float(net):.1f} net kaybınız var. Sebepleri:")
                            for neden, aciklama in yanlis_nedenleri.items():
                                # Burada eski key formatını koruyoruz: key=f"{ders}_{neden}"
                                yanlis_sayisi = st.number_input(
                                    f"{ders} - {neden}",
                                    min_value=0,
                                    max_value=int(subject_max),
                                    value=0,
                                    step=1,
                                    key=f"{ders}_{neden}"
                                )
                                if yanlis_sayisi > 0:
                                    if ders not in yanlis_analiz:
                                        yanlis_analiz[ders] = {}
                                    yanlis_analiz[ders][neden] = int(yanlis_sayisi)

                # Eksik konu tespiti (aynı mantık korunuyor)
                st.subheader("📌 Eksik Konu Tespiti")
                eksik_konular = {}
                for ders, net in ders_netleri.items():
                    subject_max = SUBJECT_MAX_QUESTIONS.get(ders, 20)
                    if float(net) < float(subject_max) * 0.6:
                        st.write(f"**{ders}** - Eksik konularınızı işaretleyin:")
                        ders_konulari = get_topic_list(ders)
                        if ders_konulari:
                            secilen_konular = st.multiselect(f"{ders} eksik konular", ders_konulari, key=f"eksik_{ders}")
                            if secilen_konular:
                                eksik_konular[ders] = secilen_konular

                # Kaydet butonu: manuel toplam_net_input varsa onu kullan, yoksa ders_netleri toplamını kullan
                if st.button("💾 Deneme Analizini Kaydet", type="primary", use_container_width=True, key="kaydet_deneme"):
                    if deneme_adi and deneme_tarihi:
                        # Derslerden otomatik toplam
                        computed_total = sum([float(v) for v in ders_netleri.values()]) if ders_netleri else 0.0
                        # Eğer kullanıcı manuel toplam girmişse (manuel > 0) onu öncelikle kullan, değilse computed_total
                        toplam_net_to_save = float(toplam_net_input) if float(toplam_net_input) > 0.0 else float(computed_total)

                        yeni_deneme = {
                            "id": len(deneme_kayitlari) + 1,
                            "adi": deneme_adi,
                            "tarih": str(deneme_tarihi),
                            "tur": deneme_turu,
                            "toplam_net": float(toplam_net_to_save),
                            "toplam_dogru": int(toplam_dogru),
                            "toplam_yanlis": int(toplam_yanlis),
                            "ders_netleri": ders_netleri,
                            "yanlis_analiz": yanlis_analiz,
                            "eksik_konular": eksik_konular,
                            "tavsiyeler": []
                        }

                        # Basit otomatik tavsiyeler (ders oranlarına göre)
                        tavsiyeler = []
                        if float(toplam_net_to_save) < 50.0:
                            tavsiyeler.append("🔴 Netiniz düşük: Öncelik temel konu tekrarları olmalı.")
                        elif float(toplam_net_to_save) < 80.0:
                            tavsiyeler.append("🟡 Orta seviye: Eksik konulara ve hız çalışmasına odaklanın.")
                        else:
                            tavsiyeler.append("🟢 İyi seviyedesiniz: Deneme pratiğini sürdürün, süre yönetimini geliştirin.")

                        for ders, net in ders_netleri.items():
                            subject_max = SUBJECT_MAX_QUESTIONS.get(ders, 20)
                            oran = float(net) / subject_max if subject_max > 0 else 0
                            if oran < 0.3:
                                tavsiyeler.append(f"📚 **{ders}**: Temel konu anlatımlarını tekrar et; kısa notlar çıkar.")
                            elif oran < 0.6:
                                tavsiyeler.append(f"📖 **{ders}**: Konu sonrası çıkmış sorular ve hedefli test çöz.")
                            elif oran < 0.8:
                                tavsiyeler.append(f"✍️ **{ders}**: Hız/şablon çalışması ile deneme başarısını arttır.")

                        yeni_deneme["tavsiyeler"] = tavsiyeler
                        deneme_kayitlari.append(yeni_deneme)

                        # Kullanıcı verilerine kaydet (mevcut fonksiyonları kullan)
                        update_user_in_csv(st.session_state.current_user, {'deneme_analizleri': json.dumps(deneme_kayitlari)})
                        st.session_state.users_db = load_users_from_csv()

                        st.success("✅ Deneme analizi başarıyla kaydedildi!")
                        st.balloons()
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error("⚠️ Lütfen deneme adı ve tarihini giriniz")

                # Geçmiş denemeleri gösterme + seçilen deneme detayları
                if deneme_kayitlari:
                    st.markdown("---")
                    st.subheader("📈 Geçmiş Denemeler")

                    deneme_listesi = [f"{d['adi']} - {d['tarih']} ({d['tur']})" for d in deneme_kayitlari]
                    secilen_deneme = st.selectbox("Analizini görüntülemek istediğiniz denemeyi seçin:", deneme_listesi, key="deneme_secim")

                    if secilen_deneme:
                        deneme_index = deneme_listesi.index(secilen_deneme)
                        deneme = deneme_kayitlari[deneme_index]

                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("📊 Toplam Net", f"{float(deneme.get('toplam_net', 0)):.1f}")
                        with col2:
                            st.metric("✅ Doğru Sayısı", deneme.get('toplam_dogru', 0))
                        with col3:
                            st.metric("❌ Yanlış Sayısı", deneme.get('toplam_yanlis', 0))
                        with col4:
                            st.metric("🎯 Deneme Türü", deneme.get('tur', '—'))

                        # Net dağılım grafiği
                        st.subheader("📊 Net Dağılımı")
                        dersler = [d for d, v in (deneme.get('ders_netleri') or {}).items() if v > 0]
                        netler = [deneme.get('ders_netleri', {}).get(d, 0) for d in dersler]
                        if dersler:
                            fig = px.bar(x=dersler, y=netler, title="Derslere Göre Net Dağılımı",
                                         labels={'x': 'Dersler', 'y': 'Net'}, color=netler,
                                         color_continuous_scale="Viridis")
                            st.plotly_chart(fig, use_container_width=True)

                        # Öneriler (kaydedilmiş öneriler gösterilsin)
                        st.subheader("💡 Kayıtlı Gelişim Tavsiyeleri")
                        for tavsiye in deneme.get('tavsiyeler', []):
                            st.write(tavsiye)

                    # ----- EN ALTA: Tüm denemelerin gidişat grafiği -----
                    st.markdown("---")
                    st.subheader("📈 Zaman İçinde Gelişim (Tüm Denemeler)")
                    tarihler = [d.get('tarih') for d in deneme_kayitlari]
                    netler = [float(d.get('toplam_net', 0)) for d in deneme_kayitlari]
                    if tarihler and any(netlers := netler):
                        gelisim_df = pd.DataFrame({"Tarih": tarihler, "Toplam Net": netler})
                        fig_line = px.line(gelisim_df, x="Tarih", y="Toplam Net", markers=True,
                                           title="Denemelerde Net Gelişimi")
                        st.plotly_chart(fig_line, use_container_width=True)

                        # Son denemeye özel ders bazlı öneriler (kısa, eyleme dönük)
                        son_deneme = deneme_kayitlari[-1]
                        low_subjects = []
                        for ders, net in (son_deneme.get('ders_netleri') or {}).items():
                            max_val = SUBJECT_MAX_QUESTIONS.get(ders, 20)
                            try:
                                oran = float(net) / float(max_val) if float(max_val) > 0 else 0
                            except Exception:
                                oran = 0
                            if oran < 0.5:
                                low_subjects.append((ders, oran))

                        st.subheader("📌 Son Denemeye Göre Öncelikli Öneriler")
                        if low_subjects:
                            for ders, oran in low_subjects:
                                st.write(f"- **{ders}** (%{oran*100:.0f}): {('Konu tekrarı ve çıkmış soru çözümü; eksik konuları parça parça kapatın.' )}")
                        else:
                            st.write("Tebrikler — son denemede ders bazında kayda değer düşük alan bulunmadı.")

                        # Genel çalışma önerileri (kaynaklı, kısa)
                        st.markdown("---")
                        st.subheader("🔎 Güvenilir Kaynaklardan Derlenen Kısa Çalışma Önerileri")
                        st.write("- Okuduğunu anlama için günlük okuma alışkanlığı (gazete/deneme/uzun paragraflar).")

            elif page == "📊 İstatistikler":
                st.markdown(f'<div class="main-header"><h1>📊 Detaylı İstatistikler</h1><p>İlerlemenizi analiz edin</p></div>', unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    total_completed = sum(data['completed'] for data in progress_data.values())
                    total_topics = count_total_topics()
                    st.metric("📊 Toplam Konu", f"{total_completed}/{total_topics}")
                with col2:
                    completion_rate = (total_completed / total_topics * 100) if total_topics > 0 else 0
                    st.metric("🎯 Tamamlanma Oranı", f"%{completion_rate:.1f}")
                with col3:
                    avg_net = 0; net_count = 0
                    topic_progress = json.loads(user_data.get('topic_progress', '{}') or '{}')
                    for topic_data in topic_progress.values():
                        try:
                            avg_net += float(topic_data)
                            net_count += 1
                        except ValueError:
                            continue
                    avg_net = (avg_net / net_count) if net_count > 0 else 0
                    st.metric("⭐ Ortalama Net", f"{avg_net:.1f}")
                
                st.subheader("📈 Ders Bazında İlerleme")
                if progress_data:
                    subjects = list(progress_data.keys())
                    percents = [data['percent'] for data in progress_data.values()]
                    fig = px.bar(x=subjects, y=percents, title="Derslere Göre Tamamlanma Oranları", labels={'x': 'Dersler', 'y': 'Tamamlanma (%)'}, color=percents, color_continuous_scale="Viridis")
                    st.plotly_chart(fig, use_container_width=True)
                    st.subheader("📋 Detaylı İlerleme Tablosu")
                    progress_df = pd.DataFrame([{'Ders': s, 'Tamamlanan': d['completed'], 'Toplam': d['total'], 'Oran (%)': d['percent']} for s, d in progress_data.items()])
                    st.dataframe(progress_df, use_container_width=True)
                else:
                    st.info("📊 Henüz yeterli veri bulunmuyor. Konu takip sayfasından ilerlemenizi kaydedin.")

if __name__ == "__main__":
    main()