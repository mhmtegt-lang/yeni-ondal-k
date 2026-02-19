import streamlit as st
import pandas as pd
import random
import logging

# Uygulama loglarını takip etmek için temel yapılandırma
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Sayfa Yapılandırması ve CSS Stilleri
st.set_page_config(page_title="Tukan Kesir Oyunu", page_icon="🦜", layout="centered")
st.markdown("""
    <style>
    .stButton>button {
        width: 100%; border-radius: 15px; border: 2px solid #ff4b4b;
        color: white; background-color: #ff4b4b; font-weight: bold; transition: 0.3s;
    }
    .stButton>button:hover { background-color: white; color: #ff4b4b; }
    .question-box { background-color: #f0f2f6; padding: 20px; border-radius: 10px; text-align: center; font-size: 24px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# 1. VERİ HAVUZU (Sorular)
QUESTIONS_BANK = [
    {"q": "2/10", "opts": ["0.2", "0.02", "0.002"], "ans": "0.2", "type": "kesir", "exp": "Paydası 10 olan kesirlerde virgülden sonra 1 basamak olur."},
    {"q": "25/1000", "opts": ["0.25", "0.025", "2.5"], "ans": "0.025", "type": "kesir", "exp": "Paydası 1000 olan kesirlerde virgülden sonra 3 basamak olur."},
    {"q": "81/10", "opts": ["8.1", "0.81", "81.0"], "ans": "8.1", "type": "kesir", "exp": "81'i 10'a böldüğümüzde tam kısım 8, ondalık kısım 1 olur."},
    {"q": "2,168", "opts": ["İki tam binde yüz altmış sekiz", "İki tam yüzde on altı sekiz"], "ans": "İki tam binde yüz altmış sekiz", "type": "ondalik", "exp": "Virgülden sonra 3 basamak 'binde' diye okunur."}
]

# 2. OYUN MOTORU VE DURUM YÖNETİMİ
def init_game():
    """Oyunun başlangıç değişkenlerini (state) ayarlar."""
    if 'phase' not in st.session_state: st.session_state.phase = 'intro'
    if 'score' not in st.session_state: st.session_state.score = 0
    if 'current_q' not in st.session_state: st.session_state.current_q = 0
    if 'username' not in st.session_state: st.session_state.username = ""
    if 'history' not in st.session_state: st.session_state.history = []
    if 'leaderboard' not in st.session_state: st.session_state.leaderboard = [] # Bulut için bellek içi skor tablosu
    if 'questions' not in st.session_state:
        # Soruları ve şıkları karıştırarak oturuma ekle
        shuffled = QUESTIONS_BANK.copy()
        random.shuffle(shuffled)
        for q in shuffled: random.shuffle(q['opts'])
        st.session_state.questions = shuffled

def reset_game():
    """Oyunu sıfırlar ve giriş ekranına döndürür."""
    st.session_state.phase = 'intro'
    st.session_state.score = 0
    st.session_state.current_q = 0
    st.session_state.history = []
    st.session_state.questions = []
    init_game()

def process_answer(selected, correct, q_data):
    """Cevabı kontrol eder, puanı günceller ve geçmişe kaydeder."""
    is_correct = (selected == correct)
    
    if is_correct:
        st.session_state.score += 5
        st.toast("Doğru! +5 Puan 🍎", icon="✅")
    else:
        st.session_state.score -= 5
        st.toast("Yanlış elma! -5 Puan", icon="❌")
        
    st.session_state.history.append({
        "Soru": q_data['q'], "Senin Cevabın": selected, "Doğru Cevap": correct,
        "Durum": "Doğru" if is_correct else "Yanlış", "Açıklama": q_data['exp']
    })
    
    st.session_state.current_q += 1
    if st.session_state.current_q >= len(st.session_state.questions):
        st.session_state.phase = 'game_over'
        # Skoru liderlik tablosuna ekle
        st.session_state.leaderboard.append({"Oyuncu": st.session_state.username, "Puan": st.session_state.score})
        st.session_state.leaderboard = sorted(st.session_state.leaderboard, key=lambda x: x["Puan"], reverse=True)
    
    st.rerun()

# 3. ARAYÜZ (UI) GÖRÜNÜMLERİ
def show_intro():
    """Giriş ve kurallar ekranı."""
    st.title("🦜 Tukan Kuşu Kesir Oyunu")
    st.info("**Kurallar:** Ekranda çıkan kesir veya ondalık gösterim için doğru elmayı seç! Doğru: +5 Puan, Yanlış: -5 Puan.")
    
    username = st.text_input("Öğrenci Adı / Takma Ad (Maksimum 20 karakter):", max_chars=20)
    if st.button("BAŞLA"):
        if username.strip():
            st.session_state.username = username.strip()
            st.session_state.phase = 'play'
            st.rerun()
        else:
            st.warning("Lütfen bir ad girin!")

def show_play():
    """Ana oyun ekranı."""
    try:
        q_data = st.session_state.questions[st.session_state.current_q]
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown(f"**Oyuncu:** {st.session_state.username}")
            st.markdown(f"<div class='question-box'>Soru: {q_data['q']}</div>", unsafe_allow_html=True)
            if q_data['type'] == 'kesir':
                st.write("👉 Bu kesrin ondalık gösterimi hangisidir?")
            else:
                st.write("👉 Bu ondalık gösterimin okunuşu hangisidir?")
                
        with col2:
            st.markdown(f"<h3 style='text-align:right; color:#2e86c1;'>Puan: {st.session_state.score}</h3>", unsafe_allow_html=True)
            st.write("")
            for idx, opt in enumerate(q_data['opts']):
                if st.button(f"🍎 {opt}", key=f"btn_{idx}"):
                    process_answer(opt, q_data['ans'], q_data)
    except Exception as e:
        logging.error(f"Oyun sırasında hata: {e}")
        st.error("Bir hata oluştu. Lütfen oyunu yeniden başlatın.")
        if st.button("Sıfırla"): reset_game(); st.rerun()

def show_game_over():
    """Oyun sonu, analiz ve liderlik tablosu ekranı."""
    st.balloons()
    st.title("Oyun Bitti! 🎉")
    st.markdown(f"### Toplam Puanın: **{st.session_state.score}**")
    
    st.subheader("Cevaplarının Analizi")
    df_history = pd.DataFrame(st.session_state.history)
    st.dataframe(df_history.style.map(lambda v: 'color: green' if v == 'Doğru' else 'color: red', subset=['Durum']), use_container_width=True)
    
    st.subheader("🏆 Liderlik Tablosu")
    if st.session_state.leaderboard:
        df_lb = pd.DataFrame(st.session_state.leaderboard)
        df_lb.index = df_lb.index + 1
        st.table(df_lb.head(10))
    
    if st.button("Tekrar Oyna"):
        reset_game()
        st.rerun()

# --- ANA ÇALIŞTIRMA MANTIĞI ---
def main():
    try:
        init_game()
        if st.session_state.phase == 'intro': show_intro()
        elif st.session_state.phase == 'play': show_play()
        elif st.session_state.phase == 'game_over': show_game_over()
    except Exception as e:
        logging.error(f"Kritik hata: {e}")
        st.error("Beklenmeyen bir sistem hatası oluştu.")

if __name__ == "__main__":
    main()
