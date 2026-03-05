import os
from google.oauth2 import service_account
from google.cloud import aiplatform

# 1. ANAHTAR KONTROLÜ
KEY_FILE = 'google_service_account.json'

print("-" * 50)
print("🕵️‍♂️ SIGMA TANI ARACI BAŞLATILIYOR...")
print("-" * 50)

if os.path.exists(KEY_FILE):
    print(f"✅ JSON Dosyası Bulundu: {KEY_FILE}")
else:
    print("❌ HATA: JSON Dosyası YOK! Lütfen dosya adını kontrol et.")
    exit()

try:
    # 2. BAĞLANTI TESTİ
    credentials = service_account.Credentials.from_service_account_file(KEY_FILE)
    print(f"✅ Kimlik Doğrulandı. Proje ID: {credentials.project_id}")
    
    # 3. MODELLERİ LİSTELEME (US-CENTRAL1)
    print("\n📦 Google Deposu Kontrol Ediliyor (Region: us-central1)...")
    aiplatform.init(project=credentials.project_id, location="us-central1", credentials=credentials)
    
    models = aiplatform.Model.list()
    
    if not models:
        print("⚠️ Depo boş görünüyor. (Bu normal olabilir, temel modeller API ile gelir.)")
    else:
        for model in models:
            print(f"   - Bulunan Model: {model.display_name}")

    # 4. GEMINI ÖZEL KONTROLÜ
    print("\n🧠 Gemini Erişimi Test Ediliyor...")
    from vertexai.generative_models import GenerativeModel
    
    # En yaygın model adlarını tek tek dene
    test_models = ["gemini-2.0-flash-exp", "gemini-2.0-flash"]
    
    found_model = False
    for model_name in test_models:
        try:
            model = GenerativeModel(model_name)
            response = model.generate_content("Hello")
            print(f"✅ BAŞARILI! Çalışan Model Bulundu: {model_name}")
            found_model = True
            break # Çalışanı bulduk, döngüden çık
        except Exception as e:
            print(f"   ❌ {model_name} ile bağlantı kurulamadı.")

    if not found_model:
        print("\n🔴 HİÇBİR MODEL ÇALIŞMADI.")
        print("👉 Çözüm: Google Cloud Console > Vertex AI > Model Garden sayfasına gidip 'Gemini' kartındaki 'ENABLE' butonuna basılmamış.")
    else:
        print("\n🚀 SİSTEM HAZIR! app.py dosyasında yukarıdaki çalışan modeli kullanmalısın.")

except Exception as e:
    print(f"\n❌ KRİTİK HATA: {str(e)}")
    print("Anahtar dosyasında yetki sorunu veya API kapalı olabilir.")

print("-" * 50)