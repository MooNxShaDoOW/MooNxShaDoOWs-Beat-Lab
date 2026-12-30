"""Requests in 15 languages -> the English words the studio's rules understand.
English, Arabic (Saudi everyday + common Gulf/Egyptian/MSA forms), Mandarin, Hindi, Spanish, French, Bengali, Portuguese,
Russian, Urdu, Turkish, Indonesian, Japanese, Korean, German. Only the request words are swapped (make, beat, genres, numbers, the action phrases); links,
file names and song names are left exactly as typed. to_english() returns (text, changed)."""
import re

# English target -> what people type (all languages together; longest phrases are matched first)
PHRASES = {
    # ---- actions (the studio's own phrases)
    " swap the instruments of ": ["بدل الآلات", "بدّل الآلات", "غير الآلات", "غيّر الآلات", "بدل الالات", "换乐器", "换一下乐器", "इंस्ट्रूमेंट बदलो", "इंस्ट्रूमेंट्स बदलो",
                                  "cambia los instrumentos", "cambiar instrumentos", "change les instruments", "changer les instruments",
                                  "ইনস্ট্রুমেন্ট বদলাও", "troca os instrumentos", "trocar instrumentos", "замени инструменты", "поменяй инструменты",
                                  "انسٹرومنٹ بدلو", "enstrümanları değiştir", "ganti instrumennya", "ganti instrumen", "楽器を入れ替えて", "楽器を入れ替え", "楽器を変えて", "악기 바꿔줘", "악기 바꿔", "악기 바꾸기", "tausch die instrumente", "instrumente tauschen", "andere instrumente"],
    " make it darker ": ["خلها أغمق", "خليها أغمق", "أغمق", "اغمق", "更暗一点", "更暗", "और डार्क करो", "और डार्क", "más oscuro", "plus sombre",
                         "আরও ডার্ক", "mais sombrio", "mais escuro", "темнее", "اور ڈارک", "daha karanlık", "bikin lebih gelap", "lebih gelap", "もっとダークに", "もっと暗く", "ダークにして", "더 어둡게", "어둡게 해줘", "mach es dunkler", "mach's dunkler", "dunkler"],
    " give it more bass ": ["زيد الباس", "باس أكثر", "باس اكثر", "低音多点", "更多低音", "और बेस", "más bajo", "más graves", "plus de basse", "plus de basses",
                    "আরও বেস", "mais grave", "больше баса", "اور بیس", "daha çok bas", "daha fazla bas", "bass lebih banyak", "tambahin bass", "tambah bass", "ベースを増やして", "ベース多め", "低音多め", "베이스 더 넣어줘", "베이스 키워줘", "베이스 더", "mehr bass"],
    " give it bigger hooks ": ["كورس أقوى", "كورس اقوى", "الكورس أقوى", "副歌更炸", "副歌大一点", "बड़े हुक", "coros más grandes", "refrains plus gros",
                       "বড় হুক", "refrões maiores", "припевы мощнее", "بڑے ہُک", "بڑے ہک", "daha büyük nakaratlar", "hook lebih nendang", "hook lebih gede", "フックを大きく", "フック強め", "훅 더 크게", "훅 더 세게", "größere hooks", "groessere hooks", "fettere hooks"],
    " give it emptier verses ": ["فضّ المقاطع", "فض المقاطع", "مقاطع أفضى", "مساحة لصوتي", "主歌空一点", "वर्स खाली करो", "versos más vacíos",
                                 "couplets plus vides", "ভার্স ফাঁকা করো", "versos mais vazios", "куплеты попустее", "ورس خالی کرو", "kıtaları boşalt", "verse lebih kosong", "kasih ruang buat vokal", "バースをスカスカに", "バースを空けて", "벌스 더 비워줘", "벌스 비우기", "leerere strophen", "platz für vocals"],
    " another take ": ["نسخة ثانية", "نسخه ثانيه", "وحدة ثانية", "واحد ثاني", "再来一版", "再来一个", "एक और टेक", "otra toma", "otra versión",
                       "une autre prise", "une autre version", "আরেকটা টেক", "outra versão", "ещё дубль", "еще дубль", "ещё вариант",
                       "ایک اور ٹیک", "bir tane daha", "versi lain", "satu lagi", "もう1テイク", "別テイク", "もう一回", "다른 테이크", "다른 버전", "하나 더", "noch ein take", "noch eine version"],
    " make it better ": ["خلها أحسن", "خليها أحسن", "حسنها", "حسّنها", "做得更好", "改进一下", "और बेहतर करो", "mejóralo", "mejora", "améliore-le",
                         "améliore", "আরও ভালো করো", "melhora", "сделай лучше", "اور بہتر کرو", "daha iyi yap", "bikin lebih bagus", "perbaiki", "もっと良くして", "改善して", "더 좋게 해줘", "더 좋게", "mach es besser", "mach's besser", "verbessern"],
    " check it ": ["افحصها", "افحصه", "شيك عليها", "检查一下", "检查", "चेक करो", "revísalo", "revisa", "vérifie", "চেক করো", "confere", "проверь",
                   "چیک کرو", "kontrol et", "cek dong", "cek", "チェックして", "確認して", "확인해줘", "체크해줘", "check das", "prüf das", "überprüf das"],
    " best quality ": ["أعلى جودة", "اعلى جودة", "أفضل جودة", "افضل جودة", "جودة عالية", "最佳质量", "最高质量", "बेस्ट क्वालिटी", "mejor calidad",
                       "meilleure qualité", "বেস্ট কোয়ালিটি", "melhor qualidade", "лучшее качество", "بیسٹ کوالٹی", "en iyi kalite", "kualitas terbaik", "最高品質", "최고 품질", "beste qualität", "beste qualitaet"],
    " hook early ": ["الكورس بدري", "كورس بدري", "副歌早点", "हुक जल्दी", "coro temprano", "refrain tôt", "হুক তাড়াতাড়ি", "refrão cedo",
                     "припев пораньше", "ہُک جلدی", "nakarat erken", "hook dari awal", "hook di awal", "フック早め", "フックを早めに", "훅 빨리", "hook früh"],
    " is everything ok? ": ["كل شي تمام", "كل شيء تمام", "一切正常吗", "सब ठीक है", "todo bien", "tout va bien", "সব ঠিক আছে", "tudo certo",
                            "всё в порядке", "все в порядке", "سب ٹھیک ہے", "her şey yolunda", "semua aman", "semuanya oke", "全部大丈夫", "大丈夫？", "다 괜찮아", "괜찮아?", "alles okay", "alles gut"],
    " remix ": ["ريمكس", "ريمكسها", "重混", "混音", "रीमिक्स", "remezcla", "রিমিক্স", "ремикс", "ریمکس", "remiks", "リミックス", "리믹스"],
    " beat like ": ["لحن مثل", "لحن زي", "بيت مثل", "بيت زي", "بيت كذا مثل", "照着做个beat", "像这样的beat", "जैसी बीट", "un beat como", "un beat comme", "এরকম বিট",
                    "um beat igual", "бит как", "جیسی بیٹ", "gibi beat", "beat kayak", "みたいなビート", "っぽいビート", "같은 비트", "ein beat wie", "beat wie"],
    " like ": ["مثل", "زي", "像", "जैसी", "जैसा", "como", "comme", "মতো", "igual a", "как у", "جیسی", "جیسا", "gibi", "kayak", "みたいな", "같은", "wie"],
    # ---- make + beat(s)
    " make ": ["سوّ لي", "سو لي", "سولي", "سوّي", "سوي", "سوّ", "سو", "اعمل لي", "اعمل", "اصنع", "أبغى", "ابغى", "أبي", "ابي", "ابغا",
               "做一个", "做个", "做", "बनाओ", "बना दो", "haz", "hazme", "crea", "quiero", "fais", "fais-moi", "crée", "je veux",
               "বানাও", "বানিয়ে দাও", "faz", "faça", "cria", "quero", "сделай", "создай", "хочу", "بناؤ", "بنا دو", "yap", "oluştur", "istiyorum", "bikinin", "bikin", "buatin", "buat", "作って", "作る", "만들어줘", "만들어", "mach mir", "mach", "erstell", "ich will"],
    " beats ": ["ألحان", "الحان", "بيتات", "beats", "节拍们", "बीट्स", "pistas", "বিটগুলো", "batidas", "битов", "биты", "бита", "بیٹس", "beatler", "beat'ler", "비트들"],
    " beat ": ["لحن", "بيت", "节拍", "beat", "बीट", "pista", "বিট", "batida", "бит", "بیٹ", "altyapı", "ビート", "비트"],
    # ---- genres (the studio's own spelling)
    " trap ": ["تراب", "ترap", "陷阱", "ट्रैप", "ট্র্যাপ", "трэп", "трап", "ٹریپ", "トラップ", "트랩"],
    " drill ": ["دريل", "钻头", "ड्रिल", "ড্রিল", "дрилл", "дрил", "ڈرل", "ドリル", "드릴"],
    " rage ": ["ريج", "ريدج", "रेज", "রেজ", "рейдж", "ریج", "レイジ", "레이지"],
    " plugg ": ["بلق", "بلاق", "प्लग", "প্লাগ", "плагг", "плаг", "پلگ", "プラグ", "플러그"],
    " phonk ": ["فونك", "फ़ोंक", "फोंक", "ফোঙ্ক", "фонк", "فونک", "フォンク", "퐁크", "폰크"],
    " g-funk ": ["جي فانك", "جي-فانك", "जी-फंक", "जी फंक", "জি-ফাঙ্ক", "джи-фанк", "جی فنک", "Gファンク", "G펑크", "지펑크"],
    " boom bap ": ["بوم باب", "بوم بأب", "布姆巴普", "बूम बैप", "বুম ব্যাপ", "бум-бэп", "бумбэп", "бум бэп", "بوم بیپ", "ブーンバップ", "ブームバップ", "붐뱁"],
    " lo-fi ": ["لوفاي", "لو فاي", "لو-فاي", "低保真", "लो-फ़ाई", "लोफ़ाई", "लो फ़ाई", "লো-ফাই", "лоу-фай", "лофай", "لو فائی", "lofi", "ローファイ", "로파이"],
    " hip hop ": ["هيب هوب", "هب هوب", "嘻哈", "हिप हॉप", "হিপ হপ", "хип-хоп", "хип хоп", "ہپ ہاپ", "ヒップホップ", "힙합"],
    " r&b ": ["ار اند بي", "آر أند بي", "ار ان بي", "آر اند بي", "节奏布鲁斯", "आर एंड बी", "আর অ্যান্ড বি", "ар-эн-би", "рнб", "آر اینڈ بی", "アールアンドビー", "알앤비"],
    # ---- Japanese particles glued to the word before them (trapのビート -> trap beat)
    " ": ["の", "を"],
    # ---- moods (23 Dec: "سو بيت تراب حزين" lost its "sad")
    " sad ": ["حزين", "حزينة", "حزينه", "حزن", "悲伤", "उदास", "triste", "দুঃখের", "грустный", "грустная", "اداس", "hüzünlü", "sedih", "悲しい", "슬픈", "traurig", "trauriger"],
    " happy ": ["سعيد", "فرحان", "مبسوط", "مفرح", "快乐", "खुश", "alegre", "feliz", "joyeux", "খুশির", "весёлый", "веселый", "خوش", "mutlu", "neşeli", "ceria", "楽しい", "신나는", "fröhlich"],
    " dark ": ["مظلم", "غامق", "سوداوي", "黑暗", "डार्क", "oscuro", "oscura", "sombre", "sombrio", "ডার্ক", "мрачный", "тёмный", "темный", "ڈارک", "karanlık", "gelap", "ダーク", "暗い", "어두운", "düster", "dunkel"],
    " chill ": ["رايق", "رايقة", "هادي", "هادئ", "مروق", "放松", "चिल", "tranquilo", "relajado", "détendu", "tranquille", "চিল", "спокойный", "чилл", "پرسکون", "sakin", "santai", "チル", "잔잔한", "entspannt"],
    " energetic ": ["حماسي", "حماسية", "طاقة", "نشيط", "有活力", "जोशीला", "enérgico", "énergique", "এনার্জেটিক", "энергичный", "پرجوش", "enerjik", "energik", "エネルギッシュ", "에너지 넘치는", "energisch"],
    " emotional ": ["عاطفي", "مؤثر", "احساس", "إحساس", "感人", "भावुक", "emotivo", "émouvant", "emocional", "আবেগের", "эмоциональный", "جذباتی", "duygusal", "emosional", "エモい", "감성적인", "emotionaler"],
    " aggressive ": ["عدواني", "عنيف", "قوي مره", "شرس", "激进", "आक्रामक", "agresivo", "agressif", "agressivo", "আগ্রাসী", "агрессивный", "جارحانہ", "agresif", "攻撃的", "공격적인", "aggressiv"],
    " romantic ": ["رومانسي", "رومانسية", "浪漫", "रोमांटिक", "romántico", "romántica", "romantique", "romântico", "romântica", "রোমান্টিক", "романтичный", "романтический", "رومانوی", "romantik", "romantis", "ロマンチック", "로맨틱한", "로맨틱", "romantisch"],
    # ---- numbers of beats
    " 2 beats ": ["لحنين", "بيتين"],
    " 2 ": ["اثنين", "ثنتين", "两个", "两", "दो", "dos", "deux", "দুটো", "দুই", "dois", "duas", "два", "две", "دو", "iki", "dua", "2つ", "二つ", "두 개", "두개", "zwei", "2개"],
    " 3 ": ["ثلاث", "ثلاثة", "ثلاثه", "三个", "तीन", "tres", "trois", "তিনটে", "তিন", "três", "три", "تین", "üç", "tiga", "3つ", "三つ", "세 개", "세개", "drei", "3개"],
    " 4 ": ["أربع", "اربع", "أربعة", "四个", "चार", "cuatro", "quatre", "চারটে", "quatro", "четыре", "چار", "dört", "empat", "4つ", "四つ", "네 개", "네개", "vier", "4개"],
    " a ": ["一个", "واحد"],
    # ---- 'and' between genres -> a comma (like '3 beats: drill, phonk, r&b')
    ", ": [" و ", "和", " और ", " y ", " et ", " আর ", " এবং ", " e ", " и ", " اور ", " ve ", " dan ", "と", " 그리고 ", " und "],
}
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹०१२३४५६७८९০১২৩৪৫৬৭৮৯：，、،؟；。！", "0123456789" * 4 + ":,,,?;.!")
_PAIRS = sorted(((p, en) for en, ps in PHRASES.items() for p in ps if p.strip().lower() != en.strip().lower()),
                key=lambda x: -len(x[0]))
_LATIN = re.compile(r"[A-Za-zÀ-ÿĞğİıŞşÇçÖöÜü']")


def _rx(p):
    s = re.escape(p.strip()) if p.strip() else re.escape(p)
    if p.startswith(" ") and p.endswith(" ") and p.strip():
        return re.compile(r"(?<=\s)" + s + r"(?=\s)", re.I)   # 'and' words need spaces around them
    if _LATIN.search(p):   # Latin-script words: whole words only ('e' must not hit 'beat')
        return re.compile(r"(?<![\wÀ-ÿĞğİıŞşÇçÖöÜü])" + s + r"(?![\wÀ-ÿĞğİıŞşÇçÖöÜü])", re.I)
    if re.search(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]", p):   # Chinese/Japanese/Korean: words run together
        return re.compile(s)
    # Arabic/Urdu/Devanagari/Bengali/Cyrillic: whole word, but Arabic 'ال' and 'و' / 'ب' prefixes are allowed
    return re.compile(r"(?<![\w\u0600-\u06ff\u0900-\u09ff\u0400-\u04ff])(?:ال|و|ب|لل)?" + s + r"(?![\w\u0600-\u06ff\u0900-\u09ff\u0400-\u04ff])")


_COMPILED = [(_rx(p), en) for p, en in _PAIRS]
# accent-free Spanish/French/Portuguese/Turkish request words: only these send an all-ASCII message through the translator
_LATIN_HINT = re.compile(r"(?i)\b(" + "|".join(sorted({re.escape(p.strip()) for p, _ in _PAIRS
                                                          if re.fullmatch(r"[A-Za-z' -]+", p.strip()) and len(p.strip()) > 2
                                                          and p.strip().lower() not in ("beats", "beat", "remix", "lofi", "dan", "kayak", "wie", "und")}, key=len, reverse=True)) + r")\b")
_AR_GENRES = [p for en, ps in PHRASES.items() if en.strip() in ("trap", "drill", "rage", "plugg", "phonk", "g-funk", "boom bap",
                                                                  "lo-fi", "hip hop", "r&b") for p in ps if re.search(r"[\u0600-\u06ff]", p)]


def to_english(text: str):
    """Swap request words from any of the 15 languages to the studio's English. Links/files untouched."""
    src = str(text or "")
    parts = re.split(r"(https?://\S+|\S+\.(?:mp3|wav|flac|m4a)\b)", src, flags=re.I)
    changed = False
    for i in range(0, len(parts), 2):
        t = parts[i].translate(_DIGITS)
        if t != parts[i]:
            changed = True
        if not re.search(r"[^\x00-\x7f]", t) and not _LATIN_HINT.search(t):
            parts[i] = t   # plain English: untouched
            continue
        t = " " + re.sub(r"([,:;?!])", r" \1 ", t) + " "
        for g_ in _AR_GENRES:   # Arabic 'and' sticks to the next word: 'دريل وفونك' -> 'drill, phonk'
            t = re.sub(r"(?<=\s)و(?=" + re.escape(g_) + ")", ", ", t)
        t = re.sub(r"(?<=[\s,])و(?=[A-Za-z])", ", ", t)   # ... also before an English genre name: 'drill وphonk'
        t = re.sub(r"(?<=[A-Za-z0-9&])\s+و\s*(?=[A-Za-z])", ", ", t)
        for rx, en in _COMPILED:
            t2 = rx.sub(en, t)
            if t2 != t:
                changed = True
                t = t2
        parts[i] = t
    out = re.sub(r"\s+", " ", "".join(parts)).strip()
    out = re.sub(r"\s+([,:;?!.])", r"\1", out)
    out = re.sub(r"(?i)\b(\d) a beat", r"\1 beats", out)
    out = re.sub(r"(?i)\bbeats? ([2-4])\b(?!\s*(?:bpm|bars?|min|sec|s\b|:\d))", r"\1 beats", out)   # Korean/Japanese order: 비트 3개 -> beat 3
    out = re.sub(r"(?i)\b([2-4]) beat\b", r"\1 beats", out)
    out = re.sub(r"(?i)\b([2-4]) (trap|drill|rage|plugg|phonk|g-funk|boom bap|lo-fi|hip hop|r&b) beat\b", r"\1 \2 beats", out)
    out = re.sub(r"(?i)\bbeat (trap|drill|rage|plugg|phonk|g-funk|boom bap|lo-fi|hip hop|r&b)\b", r"\1 beat", out)
    return (out if changed else src), changed
