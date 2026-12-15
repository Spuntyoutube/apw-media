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
    # Ethiopia (Amharic/Tigrinya; locals say tig-RAY, AH-bee, AH-dis AH-ba-ba)
    'Tigray': 'tɪɡɹˈeɪ',
    'Abiy': 'ˈɑːbiː',
    'Ahmed': 'ˈɑːmɛd',
    'birr': 'bˈɪə',
    'Addis': 'ˈadɪs',
    'Ababa': 'ˈɑːbəbə',
    'Amhara': 'amˈɑːɹa',
    'Oromia': 'ɒɹˈəʊmiə',
    'Gambella': 'ɡambˈɛla',
    'Shire': 'ʃˈiːɹeɪ',
    'Getachew': 'ɡɛtˈɑːtʃuː',
    'Reda': 'ɹˈɛda',
    'Fekadu': 'fɛkˈɑːduː',
    'Degafe': 'dɛɡˈɑːfeɪ',
    'Djibouti': 'dʒɪbˈuːti',
    'Eritrea': 'ˌɛɹɪtɹˈeɪə',
    'Birikti': 'bɪɹˈɪkti',
    'Gebremedhin': 'ɡˌɛbɹəmˈɛdhɪn',
    'Benishangul': 'bˌɛnɪʃˈaŋɡʊl',
    'Gumuz': 'ɡʊmˈʊz',
    'MIDROC': 'mˈɪdɹɒk',
    'Afreximbank': 'afɹˈɛksɪmbaŋk',
    # Sudan (Sudanese Arabic; checked against news-anchor usage)
    'Hemedti': 'hɛmˈɛdti',          # heh-MED-tee
    'Dagalo': 'dˈɑːɡaləʊ',          # DAH-ga-lo
    'Burhan': 'bʊəhˈɑːn',           # boor-HAAN
    'Darfur': 'dɑːfˈʊə',            # dar-FOOR
    'Janjaweed': 'dʒˈandʒawiːd',    # JAN-ja-weed
    'Bashir': 'baʃˈɪə',             # ba-SHEER
    'Jebel': 'dʒˈɛbɛl',             # JEH-bel
    'Amer': 'ˈɑːmɛɹ',               # AH-mer
    'Songo': 'sˈɒŋɡəʊ',
    'Fattah': 'fatˈɑː',             # fat-TAH
    'Abdel': 'ˈabdɛl',
    'Swissaid': 'swˈɪseɪd',         # SWISS-aid
    'Meroe': 'mˈɛɹəʊeɪ',            # MEH-ro-ay
    'Fasher': 'fˈɑːʃə',             # El FAH-sher
    'Obeid': 'əbˈeɪd',              # El o-BAYD
    'Kordofan': 'kˌɔːdəfˈɑːn',      # kor-do-FAHN
    'ACLED': 'ˈæklɛd',              # AK-led
    # DR Congo / Great Lakes (French/Lingala/Swahili place names; checked against regional broadcast usage)
    'Tshisekedi': 'tʃˌiːsɛkˈɛdi',   # chee-seh-KEH-dee
    'Félix': 'fˈeɪliks',
    'Kagame': 'kaɡˈɑːmeɪ',         # ka-GAH-may
    'Kabila': 'kabˈiːla',           # ka-BEE-la
    'Kinshasa': 'kɪnʃˈɑːsa',
    'Kigali': 'kɪɡˈɑːli',
    'Goma': 'ɡˈəʊma',
    'Kivu': 'kˈiːvuː',
    'Uvira': 'uːvˈiːɹa',
    'Luvungi': 'luːvˈuŋɡi',
    'Rubaya': 'ɹuːbˈaja',
    'Manono': 'manˈəʊnəʊ',
    'Lubumbashi': 'lˌuːbʊmbˈɑːʃi',
    'Mutanda': 'muːtˈanda',
    'Kamoto': 'kamˈəʊtəʊ',
    'Tenke': 'tˈɛŋkeɪ',
    'Fungurume': 'fˌʊŋɡuːɹˈuːmeɪ',
    'Gécamines': 'ʒˌeɪkamˈiːn',     # zhay-ka-MEEN (French)
    'Kenitra': 'kɛnˈiːtɹa',          # keh-NEE-tra
    'Tanger Med': 'tɑnʒˈeɪ mˈɛd',     # tahn-ZHAY MED
    'Dacia': 'dˈɑːtʃə',               # DAH-cha
    'Gotion': 'ɡˈəʊʃən',              # GO-shun
    'Somaca': 'səmˈɑːka',             # so-MAH-ka
    'Mehdi': 'mˈɛhdi',
    'Tazi': 'tˈɑːzi',
    'Citroën': 'sˈɪtɹəʊən',
    'Topolino': 'tˌɒpəlˈiːnəʊ',
    'Rabat': 'ɹəbˈɑːt',
    'dirhams': 'dˈɪəɹæmz',
    'Nangaa': 'nanɡˈɑː',
    'Corneille': 'kɔːnˈeɪ',
    'Lobito': 'luːbˈiːtuː',         # Portuguese: loo-BEE-too
    'Mota': 'mˈəʊta',
    'Engil': 'ɛnʒˈiːl',
    'Inga': 'ˈɪŋɡa',
    'KoBold': 'kˈəʊbəʊld',
    # South Africa (Doral Accords video)
    'Ramaphosa': 'ɹˌamapˈɔːsa',      # Venda/Zulu: ra-ma-PO-sa
    'Lamola': 'lamˈɔːla',            # la-MO-la
    'Roelf': 'ɹˈuːlf',               # Afrikaans oe = oo: ROOLF
    'Meyer': 'mˈeɪə',                # Afrikaans: MAY-er
    'Rasool': 'ɹasˈuːl',             # ra-SOOL
    'Ebrahim': 'ˈɛbɹahiːm',
    'AGOA': 'aɡˈəʊa',                # ah-GO-ah, as said in SA trade circles
    'Doral': 'dˈɔːɹəl',              # DOR-al
    'SAFTU': 'sˈaftuː',              # SAF-too
    'Pande': 'pˈandɛ',               # Mozambican Portuguese: PAN-deh
    'Temane': 'tɛmˈanɛ',             # teh-MAH-neh
    'Tau': 'tˈaʊ',                   # Setswana: TOW (as in how)
    'Transalloys': 'tɹˈansəlɔɪz',
    'ferrochrome': 'fˈɛɹəʊkɹəʊm',
    'Afrikaners': 'afɹɪkˈɑːnəz',     # af-ri-KAH-ners
    'Museveni': 'mˌuːsɛvˈɛni',       # moo-seh-VEH-nee
    'Musenero': 'mˌuːsɛnˈɛɹəʊ',      # moo-seh-NEH-roh
    'Tilenga': 'tɪlˈɛŋɡa',           # ti-LENG-ga
    'Hoima': 'hˈɔɪma',               # HOY-ma
    'Kabaale': 'kabˈɑːlɛ',           # ka-BAA-leh
    'CNOOC': 'sˈiːnuːk',             # SEE-nook
    'EACOP': 'ˈiːəkɒp',              # EE-a-kop
    'AFIEGO': 'afiˈeɪɡəʊ',           # a-fee-AY-go
    'Nabiruma': 'nˌabiɹˈuːma',       # na-bi-ROO-ma
    'Turkana': 'tɜːkˈɑːna',          # tur-KAH-na
    'Tanga': 'tˈaŋɡa',               # TANG-ga
    'Albertine': 'ˈalbətiːn',        # AL-ber-teen
    'Graben': 'ɡɹˈɑːbən',            # GRAH-ben
    'Afreximbank': 'afɹˈɛksɪmbaŋk',  # af-REX-im-bank
    'Stanbic': 'stˈanbɪk',
    'Suluhu': 'sulˈuːhu',            # su-LOO-hu
    'Samia': 'sˈɑːmia',              # SAH-mia
    'Suezmax': 'sˈuːɪzmaks',
    'IEEFA': 'ˌaɪiːiːˈɛfeɪ',         # spelled I-E-E-F-A
    'Mombasa': 'mɒmbˈasa',           # mom-BA-sa
    'Benin': 'bɛnˈiːn',              # beh-NEEN
}
_rx = None
def _regex():
    global _rx
    if _rx is None: _rx = re.compile(r"\b(" + "|".join(sorted(map(re.escape, LEX), key=len, reverse=True)) + r")('s)?\b")
    return _rx

def phonemes(k, text, lang='en-gb'):
    """phonemize the whole sentence with a placeholder word for each lexicon name (keeps natural prosody and
    articles like 'a' intact), then swap each placeholder's phonemes for the name's exact IPA"""
    subs = []
    def rep(m):
        subs.append(LEX[m.group(1)] + ('z' if m.group(2) else '')); return 'Qwerty' + ("'s" if m.group(2) else '')
    ph = k.tokenizer.phonemize(_regex().sub(rep, text), lang)
    pat = r"kj[ˈˌ]?uːw[ˈˌ]?ɜːti(z)?"
    assert len(re.findall(pat, ph)) == len(subs), ('placeholder mismatch', text, ph)
    it = iter(subs)
    out = re.sub(pat, lambda m: next(it), ph)
    return out

def say(k, text, voice='bm_george', speed=1.0, lang='en-gb'):
    """returns trimmed audio, sample rate"""
    if _regex().search(text): a, sr = k.create(phonemes(k, text, lang), voice=voice, speed=speed, lang=lang, is_phonemes=True)
    else: a, sr = k.create(text, voice=voice, speed=speed, lang=lang)
    nz = np.where(np.abs(a) > 0.01)[0]
    return (a[max(0, nz[0] - int(0.03*sr)): nz[-1] + int(0.06*sr)] if len(nz) else a), sr
