from googletrans import Translator, LANGUAGES
import streamlit as st
import pandas as pd
translator = Translator()

def t(text):
    if st.session_state.get('lang', 'en') == 'en':
        return text
    try:
        translated = translator.translate(text, dest=st.session_state.get('lang', 'en'))
        return translated.text
    except:
        return text
def translate_df(df, columns):
    if st.session_state.get('lang', 'en') == 'en':
        return df
    translated_df = df.copy()
    for col in columns:
        if col in translated_df.columns:
            translated_df[col] = translated_df[col].apply(lambda x: t(str(x)) if pd.notna(x) else x)
    return translated_df

def language_selector():
    if 'lang' not in st.session_state:
        st.session_state['lang'] = 'en'
    
    lang_options = {v.capitalize(): k for k, v in LANGUAGES.items()}
    
    # find current language name from code
    current_lang_name = next((k for k, v in lang_options.items() 
                               if v == st.session_state['lang']), 'English')
    
    selected_lang = st.selectbox('🌍 Language', list(lang_options.keys()),
                                  index=list(lang_options.keys()).index(current_lang_name))
    
    if lang_options[selected_lang] != st.session_state['lang']:
        st.session_state['lang'] = lang_options[selected_lang]
        st.rerun()