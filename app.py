import streamlit as st
import os
import time
import re
import math
import random
import datetime
import json
import numpy as np
from google.oauth2 import service_account
from google.cloud import storage
import vertexai
from vertexai.generative_models import GenerativeModel
from vertexai.preview.vision_models import ImageGenerationModel
from google.cloud import texttospeech
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips, VideoFileClip
from moviepy.video.fx.all import crop, fadein, fadeout
import PIL.Image

# YOUTUBE KÜTÜPHANELERİ
import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

# ---------------------------------------------------------
# 0. AYARLAR & STİL
# ---------------------------------------------------------
if not hasattr(PIL.Image, 'ANTIALIAS'): PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

st.set_page_config(page_title="SIGMA V86 | UNSTOPPABLE", page_icon="🛡️", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #000000; color: #ffffff; }
    .status-box { background-color: #111; padding: 15px; border-radius: 8px; border: 1px solid #333; margin-bottom: 10px; font-family: monospace; font-size: 14px; }
    .success-text { color: #00E676; }
    .error-text { color: #FF5252; }
    .highlight { color: #FFD700; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 1. YAPILANDIRMA
# ---------------------------------------------------------
KEY_FILE = 'google_service_account.json'
CLIENT_SECRET_FILE = 'youtube_client_secret.json'
DOWNLOAD_FOLDER = 'sigma_arsiv'
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]

if not os.path.exists(DOWNLOAD_FOLDER): os.makedirs(DOWNLOAD_FOLDER)

# ---------------------------------------------------------
# 2. BAĞLANTILAR (AI & YOUTUBE)
# ---------------------------------------------------------
@st.cache_resource
def init_ai_services():
    if not os.path.exists(KEY_FILE): return None, None, "⚠️ AI Key Yok!"
    try:
        creds = service_account.Credentials.from_service_account_file(KEY_FILE)
        vertexai.init(project=creds.project_id, credentials=creds)
        
        # GEMINI 2.0 (Global)
        brain = GenerativeModel("gemini-2.0-flash")
        print("✅ Motor: Gemini 2.0 Flash (Global) Aktif")
            
        tts = texttospeech.TextToSpeechClient(credentials=creds)
        return brain, tts, "AI Aktif"
    except Exception as e: return None, None, str(e)

brain, tts_client, ai_status = init_ai_services()

def get_youtube_service():
    """YouTube Kanalına Bağlanır (OTOMATİK SESSİZ YENİLEME MODU)"""
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                # SESSİZCE YENİLE (Browser açma!)
                print("🔄 Token süresi doldu, sistem otomatik yeniliyor...")
                creds.refresh(Request())
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())
            except Exception as e:
                print(f"❌ Token yenilenemedi: {e}")
                return None
        else:
            print("❌ Geçerli token yok. Lütfen youtube_setup.py çalıştır.")
            return None
    
    return googleapiclient.discovery.build("youtube", "v3", credentials=creds)

# ---------------------------------------------------------
# 3. YARDIMCI MOTORLAR (SANSÜR SAVAR MODU)
# ---------------------------------------------------------

def safe_ask_brain(prompt):
    """Gemini 2.0 ile konuşur. Hata alırsa bekler."""
    attempt = 1
    while True:
        try:
            res = brain.generate_content(prompt)
            return res.text
        except Exception as e:
            wait_time = 20 
            print(f"⚠️ Gemini 2.0 Hatası (Deneme {attempt}): {e}")
            time.sleep(wait_time)
            attempt += 1

def generate_asset_smart(type, content, index, duration=5):
    """Resim ve Ses Motoru (SANSÜR KORUMALI)."""
    
    # Sonsuz döngü ama ZEKİCE. Yasaklıysa değiştirir.
    prompt_to_use = content
    is_fallback = False
    
    while True: 
        try:
            if type == 'image':
                time.sleep(2) 
                
                try: 
                    # --- RESİM OLUŞTURMA DENEMESİ ---
                    vm = ImageGenerationModel.from_pretrained("imagegeneration@006")
                    # Eğer fallback (yedek) modundaysak, güvenli prompt kullan
                    final_prompt = "Abstract cinematic mystery documentary background, atmospheric lighting, high quality" if is_fallback else prompt_to_use
                    
                    imgs = vm.generate_images(prompt=final_prompt, number_of_images=1, aspect_ratio="16:9")
                    path = os.path.join(DOWNLOAD_FOLDER, f"img_{index}_{int(time.time())}.png")
                    imgs[0].save(path)
                    return path
                
                except Exception as e:
                    # --- HATA YÖNETİMİ ---
                    err_msg = str(e)
                    
                    # Eğer sorun GÜVENLİK (Policy) ise
                    if "violate" in err_msg or "blocked" in err_msg or "400" in err_msg:
                        print(f"🚫 SANSÜR: Prompt yasaklandı! Güvenli moda geçiliyor...")
                        # Bir sonraki turda güvenli prompt kullanacak
                        is_fallback = True
                        time.sleep(2) # Az bekle ve hemen güvenliyi dene
                        continue 
                    
                    # Eğer sorun KOTA (429) ise
                    elif "429" in err_msg or "Resource" in err_msg:
                        print(f"⚠️ Kota Dolu. 20 saniye bekleniyor...")
                        time.sleep(20)
                        continue
                    
                    # Başka bir sorunsa (006 bozuksa), 005'i dene
                    else:
                        print("⚠️ Model 006 hatası, 005 deneniyor...")
                        try:
                            vm = ImageGenerationModel.from_pretrained("imagegeneration@005")
                            final_prompt = "Dark mystery texture, grunge style, documentary background" if is_fallback else prompt_to_use
                            imgs = vm.generate_images(prompt=final_prompt, number_of_images=1, aspect_ratio="16:9")
                            path = os.path.join(DOWNLOAD_FOLDER, f"img_{index}_{int(time.time())}.png")
                            imgs[0].save(path)
                            return path
                        except:
                            print("⚠️ 005 de başarısız. Güvenli moda zorlanıyor...")
                            is_fallback = True
                            time.sleep(5)
                            continue

            elif type == 'audio':
                path = os.path.join(DOWNLOAD_FOLDER, f"aud_{index}_{int(time.time())}.mp3")
                try:
                    ssml_text = f'<speak><prosody rate="0.95" pitch="-1st">{content}</prosody></speak>'
                    inp = texttospeech.SynthesisInput(ssml=ssml_text)
                    voice = texttospeech.VoiceSelectionParams(language_code="en-US", name="en-US-Studio-M")
                    conf = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3)
                    resp = tts_client.synthesize_speech(input=inp, voice=voice, audio_config=conf)
                    with open(path, "wb") as f: f.write(resp.audio_content)
                    return path
                except:
                    try:
                        inp = texttospeech.SynthesisInput(text=content)
                        voice = texttospeech.VoiceSelectionParams(language_code="en-US", name="en-US-Journey-D")
                        conf = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3)
                        resp = tts_client.synthesize_speech(input=inp, voice=voice, audio_config=conf)
                        with open(path, "wb") as f: f.write(resp.audio_content)
                        return path
                    except Exception as e:
                        print(f"⚠️ Ses Hatası: {e}. 5 saniye bekleyip tekrar deniyorum...")
                        time.sleep(5)
                        continue

            elif type == 'video':
                clip = ImageClip(content).set_duration(duration)
                w, h = clip.size
                mode = random.choice(['in', 'out', 'pan_right', 'pan_left'])
                
                def effect(get_frame, t):
                    try:
                        img = get_frame(t); pil = PIL.Image.fromarray(img)
                        prog = t / duration
                        zoom_rate = 0.04 
                        if mode == 'in': 
                            s = 1 - (zoom_rate * prog)
                            cw, ch = int(w*s), int(h*s)
                            return np.array(pil.crop(((w-cw)//2, (h-ch)//2, (w-cw)//2+cw, (h-ch)//2+ch)).resize((w,h), PIL.Image.LANCZOS))
                        else: 
                            s = 0.96 + (zoom_rate * prog) 
                            cw, ch = int(w*s), int(h*s)
                            return np.array(pil.crop(((w-cw)//2, (h-ch)//2, (w-cw)//2+cw, (h-ch)//2+ch)).resize((w,h), PIL.Image.LANCZOS))
                    except: return get_frame(t)
                
                path = os.path.join(DOWNLOAD_FOLDER, f"vid_{index}_{int(time.time())}.mp4")
                clip.fl(effect).write_videofile(path, fps=24, codec="libx264", preset="ultrafast", logger=None)
                return path

        except Exception as e:
            print(f"Genel Hata ({type}): {e}. Bekleniyor...")
            time.sleep(5)
            
    return None 

def generate_full_content(topic, target_duration_min):
    """Konuyu bulur, senaryoyu yazar"""
    
    if not topic:
        trend_prompt = "Find a specific, viral, mysterious topic for a YouTube documentary. Output ONLY the topic title."
        topic = safe_ask_brain(trend_prompt).strip()
    
    required_words = int(target_duration_min * 140) 
    scene_count = int((target_duration_min * 60) / 15)
    
    script_prompt = f"""
    ROLE: Documentary Director.
    TASK: Write a script about "{topic}".
    CRITICAL:
    1. DURATION: {target_duration_min} minutes.
    2. SCENES: Exactly {scene_count} scenes.
    
    OUTPUT FORMAT:
    TITLE: [Title]
    DESCRIPTION: [Desc]
    SCENE_START
    NARRATION: [Text]
    VISUAL: [Prompt]
    SCENE_END
    ...
    """
    text = safe_ask_brain(script_prompt)
    
    title_match = re.search(r"TITLE: (.*)", text)
    desc_match = re.search(r"DESCRIPTION: ([\s\S]*?)SCENE_START", text)
    
    title = title_match.group(1) if title_match else topic
    desc = desc_match.group(1).strip() if desc_match else f"Documentary about {topic}."
    
    scenes = []
    pattern = re.compile(r"NARRATION:\s*(.*?)\s*VISUAL:\s*(.*?)(?=NARRATION:|SCENE_START|SCENE_END|$)", re.DOTALL | re.IGNORECASE)
    for m in pattern.findall(text):
        scenes.append({"text": m[0].strip(), "prompt": m[1].replace("SCENE_END","").strip()})
        
    return topic, title, desc, scenes

def upload_video_to_youtube(file_path, title, description, tags):
    """YouTube Upload Motoru"""
    youtube = get_youtube_service()
    if not youtube: 
        print("❌ YouTube Servisi Başlatılamadı!")
        return "YÜKLEME_HATASI"
    
    body = {
        'snippet': {
            'title': title[:100],
            'description': description[:4000],
            'tags': tags,
            'categoryId': '27'
        },
        'status': {
            'privacyStatus': 'public'
        }
    }
    
    try:
        media = googleapiclient.discovery.MediaFileUpload(file_path, chunksize=-1, resumable=True)
        request = youtube.videos().insert(part=','.join(body.keys()), body=body, media_body=media)
        
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status: print(f"Yükleniyor: %{int(status.progress() * 100)}")
                
        return f"https://www.youtube.com/watch?v={response['id']}"
    except Exception as e:
        print(f"⚠️ Upload Hatası: {e}")
        return "UPLOAD_FAILED"

# ---------------------------------------------------------
# 4. KOMUTA MERKEZİ
# ---------------------------------------------------------
st.title("SIGMA V86: UNSTOPPABLE 🛡️")
st.caption("Knights of the Cross | Sansür Savar Modu")

if not os.path.exists(CLIENT_SECRET_FILE):
    st.error("🚨 DİKKAT: `client_secret.json` dosyası eksik! YouTube'a yükleme yapamaz.")

c1, c2, c3 = st.columns(3)
with c1: loop_mode = st.checkbox("♾️ Akıllı Döngü (4 Saatte 1 Video)", value=True)
with c2: target_dur = st.number_input("Video Süresi (Dakika)", 1, 60, 5)
with c3: manual_topic = st.text_input("Konu (Boş bırakırsan kendi bulur)")

if st.button("🚀 İMPARATORLUĞU BAŞLAT"):
    placeholder = st.empty()
    
    while True: 
        with placeholder.container():
            st.markdown(f"### 🎬 YENİ PRODÜKSİYON: {datetime.datetime.now().strftime('%H:%M')}")
            log_box = st.empty()
            def logger(msg): log_box.markdown(f"<div class='status-box'>{msg}</div>", unsafe_allow_html=True)
            
            logger(f"🧠 Konu seçiliyor (GEMINI 2.0)...")
            topic, title, desc, scenes = generate_full_content(manual_topic, target_dur)
            logger(f"✅ Konu: {topic}\n✅ Sahne Sayısı: {len(scenes)}")
            
            full_clips = []
            progress_bar = st.progress(0)
            
            for i, s in enumerate(scenes):
                logger(f"⚙️ Sahne {i+1}/{len(scenes)} işleniyor...")
                
                # --- STRATEJİK BEKLEME ---
                if i > 0: 
                    logger(f"☕ Limit koruması için 45 saniye bekleniyor...")
                    time.sleep(45)

                img = generate_asset_smart('image', s['prompt'], i)
                aud = generate_asset_smart('audio', s['text'], i)
                
                aud_dur = AudioFileClip(aud).duration
                vid = generate_asset_smart('video', img, i, duration=aud_dur + 2.0)
                
                try:
                    v_clip = VideoFileClip(vid)
                    a_clip = AudioFileClip(aud)
                    
                    v_clip = v_clip.subclip(0, a_clip.duration) 
                    v_clip = v_clip.set_audio(a_clip)
                    v_clip = v_clip.crossfadein(0.5)
                    
                    full_clips.append(v_clip)
                except Exception as e:
                    print(f"Sahne birleştirme hatası: {e}")
                
                progress_bar.progress((i+1)/len(scenes))
            
            if len(full_clips) == 0:
                st.error("🚨 HATA: Liste boş.")
                break 
            
            logger("🎬 16:9 Master Render alınıyor...")
            pad_val = -0.5 if len(full_clips) > 1 else 0
            
            final_video = concatenate_videoclips(full_clips, method="compose", padding=pad_val)
            master_filename = f"VIDEO_{int(time.time())}.mp4"
            master_path = os.path.join(DOWNLOAD_FOLDER, master_filename)
            final_video.write_videofile(master_path, fps=24, codec="libx264", audio_codec="aac", logger=None)
            
            logger("📱 Viral Shorts kesiliyor...")
            start_t = final_video.duration * 0.3 
            end_t = min(start_t + 58, final_video.duration) 
            short_clip = final_video.subclip(start_t, end_t)
            w, h = short_clip.size
            short_clip = short_clip.crop(x1=w/2 - (h*9/16)/2, width=h*9/16, height=h).resize(height=1280)
            short_filename = f"SHORT_{int(time.time())}.mp4"
            short_path = os.path.join(DOWNLOAD_FOLDER, short_filename)
            short_clip.write_videofile(short_path, codec="libx264", audio_codec="aac", logger=None)
            
            if os.path.exists(CLIENT_SECRET_FILE):
                logger("📡 YouTube Kanalına Bağlanılıyor (OTOMATİK)...")
                try:
                    vid_link = upload_video_to_youtube(master_path, title, desc, ["documentary", "history", "mystery"])
                    logger(f"✅ YAYINDA: {vid_link}")
                    
                    short_desc = f"Watch full video here: {vid_link} \n\n {desc[:200]}"
                    short_link = upload_video_to_youtube(short_path, f"{title} #shorts", short_desc, ["shorts", "viral", "fyp"])
                    logger(f"✅ SHORTS YAYINDA: {short_link}")
                except Exception as e:
                    logger(f"⚠️ YouTube Yükleme Hatası: {e}")
            else:
                logger("⚠️ YouTube anahtarı yok. Videolar kaydedildi.")
            
            st.success(f"Bitti: {title}")
            
            c1, c2 = st.columns(2)
            with c1:
                with open(master_path, "rb") as f: st.download_button("İNDİR (16:9)", f, file_name=master_filename)
            with c2:
                with open(short_path, "rb") as f: st.download_button("İNDİR (SHORTS)", f, file_name=short_filename)

            if not loop_mode:
                st.balloons()
                break 
            
            # --- STRATEJİK DÖNGÜ BEKLEMESİ ---
            logger("💤 Sistem 4 Saat Dinleniyor (YouTube Kotasını Korumak İçin)...")
            logger("🦅 Bir sonraki video: " + (datetime.datetime.now() + datetime.timedelta(hours=4)).strftime('%H:%M'))
            
            time.sleep(14400) 
            st.rerun()