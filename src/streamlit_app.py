import pandas as pd
import streamlit as st

from search_dictionary import search_word
from search_dictionary import count_by_part_of_speech, search_word

st.title("Filipino Neologism Dictionary")
st.caption("Look up Filipino scientific and academic terms.")

with st.form("dictionary_search"):
    word = st.text_input("Enter a Filipino headword")
    submitted = st.form_submit_button("Search")

if submitted:
    word = word.strip()

    if not word:
        st.warning("Please enter a word.")
    else:
        try:
            matches, suggestions = search_word(word)
        except FileNotFoundError as error:
            st.error(str(error))
        else:
            if matches:
                for headword, gloss, part_of_speech in matches:
                    st.text(f"{headword} — {gloss} ({part_of_speech})")
            elif suggestions:
                st.info("Did you mean: " + ", ".join(suggestions) + "?")
            else:
                st.info(f"No entry found for '{word}'.")

    st.subheader("Entries by part of speech")

    try:
        counts = count_by_part_of_speech()
    except FileNotFoundError as error:
        st.error(str(error))
    else:
        summary = pd.DataFrame(counts, columns=["Part of speech", "Entries"])
        st.bar_chart(summary, x="Part of speech", y="Entries")