import google_auth_oauthlib.flow
from google.oauth2.credentials import Credentials
import os

# Ayarlar
CLIENT_SECRET_FILE = 'youtube_client_secret.json'
# Force-SSL: Tam yetki
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]

def main():
    print("🚀 YouTube SONSUZ YETKİ (Offline Mode) Kurulumu...")
    
    if not os.path.exists(CLIENT_SECRET_FILE):
        print(f"HATA: {CLIENT_SECRET_FILE} bulunamadı!")
        return

    flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
        CLIENT_SECRET_FILE, SCOPES)
    
    print("🌐 Tarayıcı açılacak. Lütfen HESAP SEÇİMİNİ YAP ve İZİN VER...")
    print("⚠️ ÖNEMLİ: Bu işlemi son kez yapıyorsun. Kanalını doğru seç.")
    
    # access_type='offline' ve prompt='consent': Bu ikisi bize "Refresh Token" verir.
    # Yani token ölse bile bot kendi kendine yeniler, sana sormaz.
    creds = flow.run_local_server(port=0, access_type='offline', prompt='consent')
    
    # Token'ı kaydet
    with open('token.json', 'w') as token:
        token.write(creds.to_json())
    
    print("\n✅ BAŞARILI! 'Sonsuz Erişim Bileti' (token.json) oluşturuldu.")
    print("🦅 Artık sistem sana sormadan token'ı kendi yenileyecek.")

if __name__ == '__main__':
    main()