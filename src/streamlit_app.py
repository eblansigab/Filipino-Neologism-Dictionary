import pandas as pd
import streamlit as st

from search_dictionary import autocomplete_english, count_by_part_of_speech, search_word

st.title("Filipino Neologism Dictionary")
st.caption("Look up Filipino scientific and academic terms.")

def choose_term(term):
    st.session_state["english_query"] = term


word = st.text_input(
    "Enter an English scientific or academic term",
    key="english_query",
    type="search",
    live=True,
).strip()

if len(word) >= 2:
    try:
        matches, typo_suggestions = search_word(word)
        completions = [] if matches else autocomplete_english(word)
    except FileNotFoundError as error:
        st.error(str(error))
    else:
        if matches:
            for index, row in enumerate(matches):
                headword, gloss, part_of_speech = row[:3]
                st.text(f"{gloss} → {headword} ({part_of_speech})")

                if len(row) > 3 and row[3]:
                    st.link_button("View source", row[3], key=f"source_{index}")
        elif completions or typo_suggestions:
            st.caption("Possible searches" if completions else "Did you mean?")
            for term in completions or typo_suggestions:
                st.button(
                    term,
                    key=f"suggestion_{term}",
                    on_click=choose_term,
                    args=(term,),
                )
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