import anthropic
import streamlit as st
from dotenv import load_dotenv
import os
import requests

load_dotenv()
api_key = os.getenv("ANTHROPIC_API_KEY")
client = anthropic.Anthropic(api_key=api_key)

@st.cache_data(ttl=900)
def sendClaude(promt, data):
    cevap = client.messages.create(model="claude-haiku-4-5-20251001", max_tokens=2000, system=promt, messages=[{"role": "user", "content": data}])
    return cevap.content[0].text

@st.cache_data(ttl=900)
def sendValApi(username, tag):
    try:
        headers = {"Authorization": os.getenv("HENRIK_API_KEY")}
        cevap = requests.get(f"https://api.henrikdev.xyz/valorant/v3/matches/eu/{username}/{tag}",headers=headers)
        return cevap.json()
    except:
        return None

@st.cache_data(ttl=900)    
def verileriEsle(data, username):
    maclar = []
    for mac in data["data"]:
        meta = mac["metadata"]

        oyuncu = None
        for p in mac["players"]["all_players"]:
            if p["name"].lower() == username.lower():
                oyuncu = p
                break
        
        if oyuncu is None:
            continue

        takim = oyuncu["team"].lower()
        has_won = mac["teams"][takim]["has_won"]

        maclar.append({
            "map"               : meta["map"],
            "kacElOynandi"      : meta["rounds_played"],
            "oyunSuresi"        : meta["game_length"] / 60, 
            "kazandi"           : "Kazandi" if has_won else "Kaybetti",
            "karakter"          : oyuncu["character"],
            "kill"              : oyuncu["stats"]["kills"],
            "ölüm"              : oyuncu["stats"]["deaths"],
            "asist"             : oyuncu["stats"]["assists"],
            "bodyshots"         : oyuncu["stats"]["bodyshots"],
            "headshots"         : oyuncu["stats"]["headshots"],
            "legshots"          : oyuncu["stats"]["legshots"],
            "harcananPara"      : oyuncu["economy"]["spent"]["overall"],
            "harcananParaOrt"   : oyuncu["economy"]["spent"]["average"],
            "yatirilanPara"     : oyuncu["economy"]["loadout_value"]["overall"],
            "yatirilanParaOrt"  : oyuncu["economy"]["loadout_value"]["average"],
            "damage_made"       : oyuncu["damage_made"],
            "damage_received"   : oyuncu["damage_received"],
            "score"             : oyuncu["stats"]["score"]
        })
    return maclar   

user = st.text_input("Riot ID", placeholder="İsim#TR1",width=500)
araButon = st.button("Ara",width=500)

if araButon and user:
    if "#" in user:
        name, tag = user.split("#", 1)
        with st.spinner("Veriler Yükleniyor..."):
            a = sendValApi(username=name, tag=tag)
        if a is None:
            st.error("API yanit vermedi")
        else:
            maclar = verileriEsle(a, name)
            with st.spinner("Analiz ediliyor..."):
                response = sendClaude("Sen bir Valorant koçusun. Sana bir oyuncunun son maç istatistikleri verilecek. Bu istatistiklere göre: - Genel performansı değerlendir - Güçlü ve zayıf yönlerini belirt - Somut gelişim önerileri sun Türkçe yanıt ver, samimi ve motive edici ol.", str(maclar))
            st.dataframe(maclar)
            if response is None:
                st.error("Claude yanit vermedi")
            else:
                st.write(response)

