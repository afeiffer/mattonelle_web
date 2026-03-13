import streamlit as st
import json
import os
from datetime import datetime

# Configurazione Pagina
st.set_page_config(page_title="I Miei Testi", layout="centered")

# Stile CSS per rendere i pulsanti simili a "mattonelle"
st.markdown("""
    <style>
    div.stButton > button {
        width: 100%;
        height: 100px;
        font-size: 20px;
        font-weight: bold;
        border-radius: 15px;
    }
    </style>
    """, unsafe_allow_html=True)

# Cartella per le note
NOTES_DIR = "archivio_note"
if not os.path.exists(NOTES_DIR):
    os.makedirs(NOTES_DIR)

# --- LOGICA DI SISTEMA ---
if 'view' not in st.session_state:
    st.session_state.view = 'home'
if 'limite_attuale' not in st.session_state:
    st.session_state.limite_attuale = 0
if 'testo_esistente' not in st.session_state:
    st.session_state.testo_esistente = ""
if 'nome_file' not in st.session_state:
    st.session_state.nome_file = None


def salva_nota(testo, limite, nome_file):
    path = os.path.join(NOTES_DIR, nome_file if nome_file.endswith(".json") else f"{nome_file}.json")
    dati = {
        "limite": limite,
        "testo": testo,
        "ultima_modifica": datetime.now().strftime("%d/%m/%Y %H:%M")
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dati, f, indent=4, ensure_ascii=False)
    st.success("Nota salvata!")
    st.session_state.view = 'home'
    st.rerun()


# --- INTERFACCIA ---

st.title("📝 Scrittore a Mattonelle")

# Vista HOME (Le 4 Mattonelle)
if st.session_state.view == 'home':
    col1, col2 = st.columns(2)

    opzioni = [
        (200, col1, "🔵"), (500, col2, "🔷"),
        (1000, col1, "💜"), (4000, col2, "🟢")
    ]

    for limite, col, icona in opzioni:
        if col.button(f"{icona}\n{limite} Caratteri"):
            st.session_state.limite_attuale = limite
            st.session_state.testo_esistente = ""
            st.session_state.nome_file = None
            st.session_state.view = 'editor'
            st.rerun()

    st.divider()
    if st.button("📦 Apri Archivio", use_container_width=True):
        st.session_state.view = 'archivio'
        st.rerun()

# Vista EDITOR
elif st.session_state.view == 'editor':
    st.subheader(f"Limite: {st.session_state.limite_attuale} caratteri")

    testo = st.text_area("Scrivi qui...", value=st.session_state.testo_esistente, height=300)
    conteggio = len(testo)

    colore = "green" if conteggio <= st.session_state.limite_attuale else "red"
    st.markdown(f"Caratteri: :{colore}[{conteggio} / {st.session_state.limite_attuale}]")

    if st.session_state.nome_file:
        nome_f = st.text_input("Nome file", value=st.session_state.nome_file, disabled=True)
    else:
        nome_f = st.text_input("Dai un nome alla nota", placeholder="es: pensieri_del_giorno")

    col_s, col_a = st.columns(2)
    if col_s.button("💾 Salva", use_container_width=True):
        if nome_f:
            salva_nota(testo, st.session_state.limite_attuale, nome_f)
        else:
            st.error("Inserisci un nome per il file!")

    if col_a.button("❌ Annulla", use_container_width=True):
        st.session_state.view = 'home'
        st.rerun()

# Vista ARCHIVIO
elif st.session_state.view == 'archivio':
    st.subheader("Archivio Note")

    tabs = st.tabs(["200", "500", "1000", "4000"])
    limiti = [200, 500, 1000, 4000]

    for i, tab in enumerate(tabs):
        with tab:
            limite_tab = limiti[i]
            files = [f for f in os.listdir(NOTES_DIR) if f.endswith(".json")]

            for f_name in files:
                with open(os.path.join(NOTES_DIR, f_name), "r", encoding="utf-8") as f:
                    dati = json.load(f)

                if dati['limite'] == limite_tab:
                    with st.expander(f"📄 {f_name}"):
                        st.write(f"Ultima modifica: {dati['ultima_modifica']}")
                        st.text(dati['testo'][:100] + "...")

                        c1, c2 = st.columns(2)
                        if c1.button("📝 Modifica", key=f"mod_{f_name}"):
                            st.session_state.limite_attuale = dati['limite']
                            st.session_state.testo_esistente = dati['testo']
                            st.session_state.nome_file = f_name
                            st.session_state.view = 'editor'
                            st.rerun()

                        if c2.button("🗑️ Elimina", key=f"del_{f_name}"):
                            os.remove(os.path.join(NOTES_DIR, f_name))
                            st.rerun()

    if st.button("⬅️ Torna alla Home"):
        st.session_state.view = 'home'
        st.rerun()