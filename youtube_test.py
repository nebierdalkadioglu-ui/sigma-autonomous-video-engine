import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
from google.oauth2.credentials import Credentials
import os

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]

def main():
    print("🕵️‍♂️ KANAL KİMLİK KONTROLÜ YAPILIYOR...")
    
    if not os.path.exists('token.json'):
        print("❌ HATA: 'token.json' dosyası yok! Önce giriş yapman lazım.")
        return

    creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    youtube = googleapiclient.discovery.build("youtube", "v3", credentials=creds)

    try:
        # Kanala ismini soralım
        request = youtube.channels().list(part="snippet", mine=True)
        response = request.execute()
        
        if "items" in response and len(response["items"]) > 0:
            channel_name = response["items"][0]["snippet"]["title"]
            print(f"\n✅ BAĞLI OLUNAN KANAL: {channel_name}")
            print(f"👉 Videolar buraya yükleniyor.")
        else:
            print("⚠️ Bir kanala bağlısın ama kanalın adı yok veya oluşturulmamış.")
            
    except Exception as e:
        print(f"❌ HATA: {e}")

if __name__ == '__main__':
    main()