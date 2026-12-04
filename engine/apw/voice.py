# Narration with a pronunciation lexicon: unfamiliar names are given exact IPA (checked against local pronunciations),
# everything else goes through the normal en-gb phonemizer. Captions keep the real spelling.
import re, numpy as np

# word -> IPA (Kokoro/espeak symbols, en-gb). Add every unusual name here, with its source, before voicing a video.
LEX = {
    # Nigeria
    'Dangote': 'dɑːŋɡˈəʊteɪ',      # Hausa/Nigerian: dan-GO-tay (default engine said DANG-goat)
    'naira': 'nˈaɪɹə',
    'Aliko': 'alˈiːkəʊ',            # ah-LEE-ko             # NAI-ra
    'Lekki': 'lˈɛkiː',
    'Warri': 'wˈɑːɹi',
    'Kaduna': 'kadˈuːna',
    'Lagos': 'lˈeɪɡɒs',
    'Jamnagar': 'dʒˈɑːmnəɡə',
    'Lamu': 'lˈɑːmuː',
    # Sahel
    'Kidal': 'kiːdˈɑːl',
    'Goïta': 'ɡˈɔɪtə',             # French IPA [ɡojta]: GOY-ta
    'Assimi': 'asˈiːmi',
    'Niger': 'niːʒˈɛə',            # francophone: nee-ZHAIR (the country)
    'Niamey': 'njˈɑːmeɪ',
    'Bamako': 'bˌamakˈəʊ',
    'Tessalit': 'tɛsalˈiːt',
    'Aguelhok': 'aɡɛlˈɒk',
    'Kati': 'kˈɑːti',
    'Sadio': 'sˈɑːdjəʊ',
    'Camara': 'kamˈɑːɹə',
    'Tchiani': 'tʃjˈɑːni',
    'Tinzaouaten': 'tˌinzawatˈɛn',
    'Azawad': 'ˌɑːzəwˈɑːd',
    'Wagner': 'vˈɑːɡnə',
    'Ouagadougou': 'wˌɑːɡədˈuːɡuː',
    'Bishoftu': 'bɪʃˈɒftuː',
}
_rx = None
def _regex():
    global _rx
    if _rx is None: _rx = re.compile(r"\b(" + "|".join(sorted(map(re.escape, LEX), key=len, reverse=True)) + r")('s)?\b")
    return _rx

def phonemes(k, text, lang='en-gb'):
    out, pos = [], 0
    for m in _regex().finditer(text):
        if m.start() > pos: out.append(k.tokenizer.phonemize(text[pos:m.start()], lang))
        out.append(LEX[m.group(1)] + ('z' if m.group(2) else '')); pos = m.end()
    if pos < len(text): out.append(k.tokenizer.phonemize(text[pos:], lang))
    return ' '.join(p.strip() for p in out if p.strip())

def say(k, text, voice='bm_george', speed=1.0, lang='en-gb'):
    """returns trimmed audio, sample rate"""
    if _regex().search(text): a, sr = k.create(phonemes(k, text, lang), voice=voice, speed=speed, lang=lang, is_phonemes=True)
    else: a, sr = k.create(text, voice=voice, speed=speed, lang=lang)
    nz = np.where(np.abs(a) > 0.01)[0]
    return (a[max(0, nz[0] - int(0.03*sr)): nz[-1] + int(0.06*sr)] if len(nz) else a), sr
