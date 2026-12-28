"""Session report -> Word (.docx), MooNxShaDoOW's way: a clean, professional right-to-left Arabic report - title band,
score cards, native Word charts (team scores, clarity and drums across the beat, signature instruments),
status-coloured tables - with the team's standard notes translated to Arabic.
The studio's .txt reports are NEVER changed: this only reads them (and the matching JSON report for the chart
data) and writes a copy to <studio>\\logs\\sessions\\word\\<same name>.docx.

Run by itself (or with make_word_reports.bat) to convert every report without a Word copy yet ('--redo' remakes
all); the studio also calls to_word() after each new beat / remix. Pure Python - no extra packages."""
import json
import os
import re
import sys
import time
import zipfile
from xml.sax.saxutils import escape

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import report_i18n as _i18n   # the 11 report languages (everyday speech) - report_i18n.py

LANG = "en"   # set per report by to_word()


def L(key):
    """A report string in the current language (keys are the report's original Arabic)."""
    return _i18n.tr(key, LANG)


def report_language() -> str:
    """The language the user picked (MooNxShaDoOW's Beat Lab settings); English if none."""
    try:
        import studio_paths as sp_
        c = sp_.CFG.get("report_lang")
        if c:
            return _i18n.lang_code(c)
    except Exception:
        pass
    for p in (os.path.join(_HERE, "app", "app_settings.json"),):
        try:
            with open(p, encoding="utf-8") as fh:
                c = json.load(fh).get("report_lang")
            if c:
                return _i18n.lang_code(c)
        except Exception:
            pass
    return "en"


def _meta():
    return _i18n.LANGS[_i18n.lang_code(LANG)]


def _rtl_doc():
    return _meta()[2]   # the studio's folder - wherever it was installed or exported to
try:
    import studio_paths as _sp
    _LOGS = _sp.LOG_DIR
except Exception:
    _LOGS = os.path.join(_HERE, "logs")
SESSIONS = os.path.join(_LOGS, "sessions")
WORD_DIR = os.path.join(SESSIONS, "word")
REPORTS = os.path.join(_LOGS, "reports")

NAVY, INK, MUTED, LINE = "1F2A44", "202124", "6B7280", "E5E7EB"
GREEN, GREEN_BG = "137333", "E6F4EA"
AMBER, AMBER_BG = "B06000", "FEF7E0"
RED, RED_BG = "C5221F", "FCE8E6"
BLUE = "3B5BDB"
ZEBRA, CARD = "F8F9FA", "F1F3F4"
PAGE_W = 9900   # usable width (twips) on A4 with 1000-twip margins
EMU_W = 6286500  # the same width in EMU (charts)

ROLE_AR = {"Producer": "المنتج الموسيقي", "Listener": "المستمع", "Singer": "المغني", "Rapper": "مغني الراب", "DJ": "الدي جي",
           "Engineer": "مهندس الصوت", "A&R": "مسؤول التقييم الفني", "Researcher": "الباحث", "Critic": "الناقد",
           "Arranger": "المنسق الموسيقي", "Instrument Specialist": "أخصائي الآلات", "Reference Matcher": "مطابق المرجع",
           "Head of Quality": "رئيس الجودة", "Team": "الفريق", "Listener/DJ": "المستمع / الدي جي",
           "A&R/Producer": "التقييم الفني / المنتج"}
ACTION_AR = {"plans": "يخطط", "did": "نفّذ", "tried": "جرّب", "looked up": "بحث", "complained": "اعترض", "checked": "تحقق",
             "decided": "قرر", "listened per instrument": "استمع لكل آلة", "listened": "استمع"}

# the team's standard phrases -> Arabic (numbers kept); anything not listed stays in English
_TR = [
    (r"\(DJ's filtered intro/outro - by design\)", "مقدمة/خاتمة مفلترة من الدي جي - مقصودة"),
    (r"smeared \(clarity ([\d.]+) vs ([\d.]+) elsewhere\)", r"صوت غير نقي (الوضوح \1 مقابل \2 في بقية المقاطع)"),
    (r"drums go soft \(punch ([\d.]+) vs ([\d.]+)\)", r"الطبول ضعيفة (القوة \1 مقابل \2)"),
    (r"(\d+) choked note\(s\)", r"\1 نغمة مقطوعة"),
    (r"(\d+) sudden timbre jump\(s\)", r"\1 قفزة مفاجئة في الصوت"),
    (r"(\d+) dropout\(s\)", r"\1 انقطاع"),
    (r"glitchy \((.+?)\)", r"خلل: \1"),
    (r"off-genre sound crept in: (.+)", r"صوت دخيل على النوع: \1"),
    (r"lost the (.+?) here", r"اختفى \1 هنا"),
    (r"tone - target ([\d.]+)% bass / ([\d.]+)% highs, got ([\d.]+)% / ([\d.]+)%.*",
     r"توازن الصوت: المطلوب باس \1% وترددات عالية \2% - النتيجة \3% / \4%"),
    (r"width - (?:at least|target) ([\d.]+), got ([\d.]+)", r"اتساع الصوت: المطلوب \1 - النتيجة \2"),
    (r"the take's clarity survives the mix.*?take ([\d.]+), finished beat ([\d.]+)", r"بقاء الوضوح بعد المكساج: \1 قبل - \2 بعد"),
    (r"instruments keep their sustain - choked notes: take (\d+), finished beat (\d+)",
     r"استمرار النغمات: نغمات مقطوعة \1 قبل - \2 بعد"),
    (r"glitch-free instruments - (\d+) glitch\(es\) left \(at (.+)\)", r"خلو الآلات من الأخطاء: \1 خطأ متبقٍ (عند \2)"),
    (r"glitch-free instruments - (\d+) glitch\(es\) left", r"خلو الآلات من الأخطاء: \1 خطأ متبقٍ"),
    (r"stays on the genre's instruments - heard (.+?); missing (.+)$", r"آلات النوع: سُمع \1 - مفقود: \2"),
    (r"stays on the genre's instruments - heard (.+)$", r"آلات النوع: سُمع \1"),
    (r"loudness - gentle master target ([-\d.]+) LUFS.*?got ([-\d.]+)",
     r"مستوى الصوت: ماستر لطيف يحافظ على الوضوح - المطلوب \1 LUFS - النتيجة \2"),
    (r"loudness - target ([-\d.]+) LUFS, got ([-\d.]+)", r"مستوى الصوت: المطلوب \1 LUFS - النتيجة \2"),
    (r"hook by 1:00 - Hook 1 at (\S+)", r"الكورس قبل الدقيقة الأولى: الكورس الأول عند \1"),
    (r"open verses - vocal range (\d+)% .*", r"مساحة الغناء في المقاطع: \1% من الصوت في نطاق الغناء (مزدحم فوق 72%)"),
    (r"hooks stand out - lift ([+-][\d.]+) dB.*", r"بروز الكورس: ارتفاع \1 dB (المطلوب +3 أو أكثر)"),
    (r"^transitions added$", "الانتقالات الموسيقية: أضيفت"),
    (r"^transitions not added$", "الانتقالات الموسيقية: لم تُضف"),
    (r"^transitions off, as asked$", "الانتقالات الموسيقية: أُلغيت بطلبك"),
    (r"(\d+)-bar verse planned, verse 1 really has (\d+) bars.*", r"المقطع الأول: المخطط \1 مازورة - الفعلي \2"),
    (r"(.+?) heard in (\d+)% of the sections \(measured in the low end\)(?: - missing at (.+))?",
     r"\1: موجود في \2% من المقاطع (مقاس في الترددات المنخفضة) - يغيب عند \3"),
    (r"(.+?) heard in (\d+)% of the sections(?: - missing at (.+))?", r"\1: موجود في \2% من المقاطع - يغيب عند \3"),
    (r"each 10 s section vs its closest moment in (?:the reference|the original song) - typical section (\d+)%[^;]*; drifts most at (.+)",
     r"التشابه مقطعاً بمقطع: المقطع المعتاد \1% - أبعد المقاطع: \2"),
    (r"each 10 s section vs its closest moment in (?:the reference|the original song) - typical section (\d+)%.*",
     r"التشابه مقطعاً بمقطع: المقطع المعتاد \1% - لا يبتعد أي مقطع"),
    (r"the remix follows the song's quiet and loud parts \(match ([\d.]+)[^)]*\)(?:; biggest change at (.+))?",
     r"الريمكس يتبع ترتيب الأغنية: التطابق \1 - أكبر تغيير عند \2"),
    (r"the (.+?) is missing in (\d+) of (\d+) sections", r"\1 مفقود في \2 من \3 مقاطع"),
    (r"(\d+:\d\d) drifts furthest from (?:the reference|the original song) \((\d+)%\)", r"\1 الأبعد عن المرجع (\2%)"),
    (r"the mix lost clarity \(take ([\d.]+) -> beat ([\d.]+)\).*", r"المكساج فقد الوضوح (\1 ← \2)"),
    (r"both hook markers sit on real section starts \((.+?)\)", r"علامتا الكورس على بداية مقاطع حقيقية (\1)"),
    (r"vocal clear - ([+-][\d.]+) dB over the backing, covered (\d+)%.*",
     r"وضوح الصوت الغنائي: \1 dB فوق الموسيقى، مغطى \2%"),
    # why a beat is the way it is (why.py), and the checks of the genres with a form or chords of their own (genre_ways.py, club_form.py)
    (r"(\d+) BPM: the usual tempo of (.+?) is (\d+) to (\d+)\.", r"\1 BPM: السرعة المعتادة في \2 من \3 إلى \4."),
    (r"(\d+) BPM: the tempo you chose\.", r"\1 BPM: السرعة اللي اخترتها."),
    (r"The tune: (.+?), a typical sound of (.+?)\.", r"آلة اللحن: \1، صوت معروف في \2."),
    (r"The tune: (.+?), your choice\.", r"آلة اللحن: \1، من اختيارك."),
    (r"No hook: many (.+?) songs have none\.", r"بدون كورس: كثير من أغاني \1 ما فيها كورس."),
    (r"The hook comes first: many (.+?) songs start with it\.", r"الكورس أول: كثير من أغاني \1 تبدأ فيه."),
    (r"Drums alone at the start and the end: a DJ can mix (.+?) in and out there\.", r"درامز لحالها في البداية والنهاية: الدي جي يقدر يدخل \1 ويطلع منه هناك."),
    (r"no hook, on purpose: (\d+) long verses \(([\d, ]+) bars\)", r"بدون كورس عن قصد: \1 مقاطع طويلة (\2 مازورة)"),
    (r"a short intro \((\d+)s\), then the verse", r"مقدمة قصيرة (\1 ث)، بعدها المقطع"),
    (r"the hook comes first, on purpose: Hook 1 at (\S+), after an intro of (\d+)s", r"الكورس أول عن قصد: الكورس 1 عند \1، بعد مقدمة \2 ث"),
    (r"(\d+) hooks, 40 s or more apart", r"\1 كورسات، بينها 40 ثانية أو أكثر"),
    (r"one chord from outside the key: (\S+) for (\S+), borrowed from the minor key; the bass and the tune go with it", r"كورد واحد من خارج السلم: \1 بدل \2، مستعار من السلم الصغير؛ الباس واللحن يمشون معه"),
    (r"one chord from outside the key: (\S+) for (\S+), borrowed from the dorian scale; the bass and the tune go with it", r"كورد واحد من خارج السلم: \1 بدل \2، مستعار من سلم الدوريان؛ الباس واللحن يمشون معه"),
    (r"one chord from outside the key: (\S+) for (\S+), which pulls to the (\S+); the bass and the tune go with it", r"كورد واحد من خارج السلم: \1 بدل \2، ويسحب إلى \3؛ الباس واللحن يمشون معه"),
    (r"one minor chord moved along whole, the bass and the tune go with it", "كورد صغير واحد يتحرك كامل، والباس واللحن يمشون معه"),
    (r"one short tense note in the hook, a half step from where it goes", "نوتة قصيرة مشدودة في الكورس، نص خطوة عن النوتة اللي تروح لها"),
    (r"parts without chords, on purpose: only the cowbell, the bass and the drums when the hooks begin and in parts of the verses", "أجزاء بدون كوردات عن قصد: بس الكاوبل والباس والدرامز في بداية الكورسات وفي أجزاء من المقاطع"),
    (r"parts without chords, on purpose: only the cowbell, the bass and the drums when the hooks begin", "أجزاء بدون كوردات عن قصد: بس الكاوبل والباس والدرامز في بداية الكورسات"),
    (r"parts without chords, on purpose: only the cowbell, the bass and the drums in parts of the verses", "أجزاء بدون كوردات عن قصد: بس الكاوبل والباس والدرامز في أجزاء من المقاطع"),
    (r"club form: (\d+) bars of drums first, no tune before the groove", r"ترتيب نادي: \1 مازورة درامز أول، وما فيه لحن قبل الإيقاع"),
    (r"(\d+) drops at (.+?), with kick and bass", r"\1 دروب عند \2، مع الكيك والباس"),
    (r"the kick is out in the breakdown", "الكيك يوقف في البريك داون"),
    (r"(\d+) bars of drums to mix out on", r"\1 مازورة درامز للخروج منها"),
    (r"(\d+) bars of drums to mix in on", r"\1 مازورة درامز للدخول عليها"),
    (r"the hook opens the song, then (\d+) bars for the verse", r"الكورس يفتح الأغنية، بعدها \1 مازورة للمقطع"),
    (r"no hook to wait for: (\d+) bars to write on from the start", r"ما فيه كورس تنتظره: \1 مازورة تكتب عليها من البداية"),
    (r"a DJ intro: drums first, on purpose", "مقدمة دي جي: الدرامز أول عن قصد"),
    (r"the intro isn't one to mix in on", "المقدمة ما تصلح لدخول الدي جي"),
    (r"the chord from outside the key \((.+?)\) clashes with the (.+?) at (\d+)s", r"الكورد من خارج السلم (\1) يتعارض مع \2 عند \3 ث"),
    (r"the moved chord clashes with the (.+?) at (\d+)s", r"الكورد المتحرك يتعارض مع \1 عند \2 ث"),
    (r"chords, bass and tune turn the corner together", "الكوردات والباس واللحن يتغيرون مع بعض"),
    (r"the bass stays behind when a chord comes early", "الباس يتأخر لما الكورد يجي بدري"),
    (r"chords are struck right beside the bass", "الكوردات تنضرب جنب الباس مو معه"),
    (r"the riff hangs on a note outside the chord", "الريف معلق على نوتة برا الكورد"),
    (r"the tense note of the hook doesn't resolve", "النوتة المشدودة في الكورس ما توصل لنهايتها"),
    (r"the part without chords at (\d+)s isn't cowbell, bass and drums", r"الجزء بدون كوردات عند \1 ث مو كاوبل وباس ودرامز"),
]


def _ar(text):
    """Translate the team's standard phrases into the report's language; anything else stays as the team wrote it."""
    t = str(text)
    for pat, rep in _TR:
        t = re.sub(pat, L(rep), t)
    # genre and instrument names always stay in English (MooNxShaDoOW 17 Dec: one spelling everywhere - easier to work with)
    for tail in (" - يغيب عند", " - أكبر تغيير عند"):   # nothing measured after it -> drop the phrase
        t = re.sub(re.escape(L(tail)) + r"\s*$", "", t)
    return t.strip()


# ------------------------------------------------------------------ tiny .docx writer
_ARABIC = re.compile(r"[\u0600-\u06FF]")
NS_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_C = "http://schemas.openxmlformats.org/drawingml/2006/chart"


def _run(text, bold=False, color=None, size=None, fill=None):
    """Arabic text runs right-to-left (Arabic proofing); English/numbers keep their order and are not spell-checked."""
    rtl = bool(_ARABIC.search(str(text)))
    m_ = _meta()
    ea = f" w:eastAsia=\"{m_[5]}\"" if m_[5] else ""
    rpr = f"<w:rFonts w:ascii=\"Arial\" w:hAnsi=\"Arial\" w:cs=\"{m_[4]}\"{ea}/>"
    if bold:
        rpr += "<w:b/><w:bCs/>"
    rpr += "" if rtl else "<w:noProof/>"
    if color:
        rpr += f"<w:color w:val=\"{color}\"/>"
    sz = int((size or 10.5) * 2)
    rpr += f"<w:sz w:val=\"{sz}\"/><w:szCs w:val=\"{sz}\"/>"
    if fill:
        rpr += f"<w:shd w:val=\"clear\" w:color=\"auto\" w:fill=\"{fill}\"/>"
    rpr += "<w:rtl/>" if rtl else ""
    tag = m_[3]
    rpr += (f"<w:lang w:val=\"en-US\" w:bidi=\"{tag}\"/>" if m_[2] or tag[:2] in ("hi", "bn")
            else f"<w:lang w:val=\"{tag}\" w:eastAsia=\"{tag}\"/>")
    return f"<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space=\"preserve\">{escape(str(text))}</w:t></w:r>"


def _p(*runs, align=None, after=60, before=0, border=None, keep=False):
    """Arabic paragraphs run right-to-left; an English-only paragraph stays left-to-right (times keep their order)."""
    rtl = any("<w:rtl/>" in r for r in runs)
    align = align or ("right" if rtl else "left")
    ppr = "<w:keepNext/>" if keep else ""
    if border:
        ppr += f"<w:pBdr><w:bottom w:val=\"single\" w:sz=\"12\" w:space=\"4\" w:color=\"{border}\"/></w:pBdr>"
    ppr += f"<w:spacing w:before=\"{before}\" w:after=\"{after}\" w:line=\"264\" w:lineRule=\"auto\"/>"
    ppr += ("<w:bidi/>" if rtl else "<w:bidi w:val=\"0\"/>") + f"<w:jc w:val=\"{align}\"/>"
    return f"<w:p><w:pPr>{ppr}</w:pPr>{''.join(runs)}</w:p>"


def _cell(content, width, fill=None, valign="center", pad=100):
    tcpr = f"<w:tcW w:w=\"{width}\" w:type=\"dxa\"/>"
    if fill:
        tcpr += f"<w:shd w:val=\"clear\" w:color=\"auto\" w:fill=\"{fill}\"/>"
    tcpr += (f"<w:tcMar><w:top w:w=\"{pad}\" w:type=\"dxa\"/><w:bottom w:w=\"{pad}\" w:type=\"dxa\"/>"
             f"<w:left w:w=\"120\" w:type=\"dxa\"/><w:right w:w=\"120\" w:type=\"dxa\"/></w:tcMar>")
    tcpr += f"<w:vAlign w:val=\"{valign}\"/>"
    return f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{content or _p(_run(''))}</w:tc>"


def _table(rows, widths, header=None, zebra=True, lines=True, fills=None):
    """rows: [[cell xml, ...]]; header: [labels] -> a navy header row. Horizontal hairlines only, no vertical lines."""
    hl = f"<w:insideH w:val=\"single\" w:sz=\"4\" w:color=\"{LINE}\"/>" if lines else "<w:insideH w:val=\"nil\"/>"
    bot = f"<w:bottom w:val=\"single\" w:sz=\"4\" w:color=\"{LINE}\"/>" if lines else "<w:bottom w:val=\"nil\"/>"
    borders = f"<w:top w:val=\"nil\"/><w:left w:val=\"nil\"/>{bot}<w:right w:val=\"nil\"/>{hl}<w:insideV w:val=\"nil\"/>"
    x = (f"<w:tbl><w:tblPr>{'<w:bidiVisual/>' if _rtl_doc() else ''}<w:tblW w:w=\"{sum(widths)}\" w:type=\"dxa\"/><w:tblLayout w:type=\"fixed\"/>"
         f"<w:tblBorders>{borders}</w:tblBorders></w:tblPr><w:tblGrid>"
         + "".join(f"<w:gridCol w:w=\"{w}\"/>" for w in widths) + "</w:tblGrid>")
    if header:
        x += "<w:tr><w:trPr><w:tblHeader/></w:trPr>" + "".join(
            _cell(_p(_run(h, bold=True, color="FFFFFF", size=10), after=0), w, NAVY) for h, w in zip(header, widths)) + "</w:tr>"
    for i, r in enumerate(rows):
        x += "<w:tr><w:trPr><w:cantSplit/></w:trPr>"
        for j, (c, w) in enumerate(zip(r, widths)):
            f_ = (fills[i][j] if fills and i < len(fills) and fills[i] and j < len(fills[i]) else None) or (ZEBRA if zebra and i % 2 else None)
            x += _cell(c, w, f_)
        x += "</w:tr>"
    return x + "</w:tbl>" + _p(_run(""), after=120)


def _heading(text, sub=""):
    runs = [_run(text, bold=True, size=15, color=NAVY)]
    if sub:
        runs.append(_run("   " + sub, size=9, color=MUTED))
    return _p(*runs, before=240, after=140, border=NAVY, keep=True)


def _role_runs(role, size=10.5):
    parts = [p.strip() for p in str(role).split("+") if p.strip()]
    ar = " + ".join(L(ROLE_AR[p]) if p in ROLE_AR else p for p in parts)
    en = " + ".join(parts)
    return [_run(ar, bold=True, size=size, color=INK)] + ([] if ar == en else [_run("  " + en, size=7.5, color=MUTED)])


def _status(ok):
    return (_p(_run(L("✓ تحقق") if ok else L("✗ لم يتحقق"), bold=True, size=9.5, color=GREEN if ok else RED), align="center", after=0),
            GREEN_BG if ok else RED_BG)


# ------------------------------------------------------------------ native Word charts (DrawingML)
def _attr(v):
    """A value safe inside an XML attribute (number formats like 0"%" contain quotes)."""
    return escape(str(v)).replace('"', "&quot;")


class _Charts:
    """Collects the charts of one document: each becomes word/charts/chartN.xml, shown inline where it is placed."""

    def __init__(self):
        self.parts = []

    def _inline(self, rid, n, cy):
        return (f"<w:p><w:pPr><w:jc w:val=\"center\"/><w:spacing w:after=\"160\"/></w:pPr><w:r><w:drawing>"
                f"<wp:inline distT=\"0\" distB=\"0\" distL=\"0\" distR=\"0\"><wp:extent cx=\"{EMU_W}\" cy=\"{cy}\"/>"
                f"<wp:effectExtent l=\"0\" t=\"0\" r=\"0\" b=\"0\"/><wp:docPr id=\"{100 + n}\" name=\"Chart {n}\"/><wp:cNvGraphicFramePr/>"
                f"<a:graphic xmlns:a=\"{NS_A}\"><a:graphicData uri=\"{NS_C}\">"
                f"<c:chart xmlns:c=\"{NS_C}\" xmlns:r=\"{NS_R}\" r:id=\"{rid}\"/></a:graphicData></a:graphic>"
                f"</wp:inline></w:drawing></w:r></w:p>")

    @staticmethod
    def _txpr(size=900, color=INK, bold=False):
        return (f"<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz=\"{size}\" b=\"{1 if bold else 0}\">"
                f"<a:solidFill><a:srgbClr val=\"{color}\"/></a:solidFill><a:latin typeface=\"Arial\"/><a:cs typeface=\"Arial\"/>"
                f"</a:defRPr></a:pPr><a:endParaRPr lang=\"ar-SA\"/></a:p></c:txPr>")

    @staticmethod
    def _cat(labels, col="A"):
        pts = "".join(f"<c:pt idx=\"{i}\"><c:v>{escape(str(v))}</c:v></c:pt>" for i, v in enumerate(labels))
        return (f"<c:cat><c:strRef><c:f>Sheet1!${col}$2:${col}${len(labels) + 1}</c:f><c:strCache><c:ptCount val=\"{len(labels)}\"/>"
                f"{pts}</c:strCache></c:strRef></c:cat>")

    @staticmethod
    def _val(values, col, fmt="General"):
        pts = "".join(f"<c:pt idx=\"{i}\"><c:v>{float(v):g}</c:v></c:pt>" for i, v in enumerate(values) if v is not None)
        return (f"<c:val><c:numRef><c:f>Sheet1!${col}$2:${col}${len(values) + 1}</c:f><c:numCache><c:formatCode>{fmt}</c:formatCode>"
                f"<c:ptCount val=\"{len(values)}\"/>{pts}</c:numCache></c:numRef></c:val>")

    @staticmethod
    def _tx(name, col):
        return (f"<c:tx><c:strRef><c:f>Sheet1!${col}$1</c:f><c:strCache><c:ptCount val=\"1\"/><c:pt idx=\"0\"><c:v>{escape(name)}</c:v>"
                f"</c:pt></c:strCache></c:strRef></c:tx>")

    @staticmethod
    def _axes(cat_pos, val_pos, vmin, vmax, major, fmt="General", gridlines=True, cat_reverse=False):
        grid = f"<c:majorGridlines><c:spPr><a:ln w=\"6350\"><a:solidFill><a:srgbClr val=\"{LINE}\"/></a:solidFill></a:ln></c:spPr></c:majorGridlines>" if gridlines else ""
        noline = "<c:spPr><a:ln><a:noFill/></a:ln></c:spPr>"
        return (f"<c:catAx><c:axId val=\"1\"/><c:scaling><c:orientation val=\"{'maxMin' if cat_reverse else 'minMax'}\"/></c:scaling>"
                f"<c:delete val=\"0\"/><c:axPos val=\"{cat_pos}\"/><c:numFmt formatCode=\"General\" sourceLinked=\"0\"/>"
                f"<c:majorTickMark val=\"none\"/><c:minorTickMark val=\"none\"/><c:tickLblPos val=\"nextTo\"/>"
                f"<c:spPr><a:ln w=\"6350\"><a:solidFill><a:srgbClr val=\"{LINE}\"/></a:solidFill></a:ln></c:spPr>"
                + _Charts._txpr(850, MUTED) + "<c:crossAx val=\"2\"/><c:crosses val=\"autoZero\"/><c:auto val=\"1\"/>"
                f"<c:lblAlgn val=\"ctr\"/><c:lblOffset val=\"100\"/><c:noMultiLvlLbl val=\"0\"/></c:catAx>"
                f"<c:valAx><c:axId val=\"2\"/><c:scaling><c:orientation val=\"minMax\"/><c:max val=\"{vmax}\"/><c:min val=\"{vmin}\"/></c:scaling>"
                f"<c:delete val=\"0\"/><c:axPos val=\"{val_pos}\"/>{grid}<c:numFmt formatCode=\"{_attr(fmt)}\" sourceLinked=\"0\"/>"
                f"<c:majorTickMark val=\"none\"/><c:minorTickMark val=\"none\"/><c:tickLblPos val=\"nextTo\"/>{noline}"
                + _Charts._txpr(800, MUTED) + f"<c:crossAx val=\"1\"/><c:crosses val=\"{'max' if cat_reverse else 'autoZero'}\"/>"
                f"<c:crossBetween val=\"between\"/><c:majorUnit val=\"{major}\"/></c:valAx>")

    def _space(self, plot, legend=False):
        leg = ("<c:legend><c:legendPos val=\"t\"/><c:overlay val=\"0\"/>" + self._txpr(900, INK) + "</c:legend>") if legend else ""
        return (f"<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
                f"<c:chartSpace xmlns:c=\"{NS_C}\" xmlns:a=\"{NS_A}\" xmlns:r=\"{NS_R}\"><c:roundedCorners val=\"0\"/>"
                f"<c:chart><c:autoTitleDeleted val=\"1\"/><c:plotArea><c:layout/>{plot}</c:plotArea>{leg}"
                f"<c:plotVisOnly val=\"1\"/><c:dispBlanksAs val=\"gap\"/></c:chart>"
                f"<c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>" + self._txpr(900) + "</c:chartSpace>")

    def _add(self, xml, cy):
        n = len(self.parts) + 1
        rid = f"rIdC{n}"
        self.parts.append((f"chart{n}.xml", rid, xml))
        return self._inline(rid, n, cy)

    def bars(self, labels, values, colors, vmax, fmt="General", major=None):
        """Horizontal bars, one colour per bar, value labels at the end of each bar."""
        dpts = "".join(f"<c:dPt><c:idx val=\"{i}\"/><c:invertIfNegative val=\"0\"/><c:bubble3D val=\"0\"/>"
                       f"<c:spPr><a:solidFill><a:srgbClr val=\"{c}\"/></a:solidFill></c:spPr></c:dPt>" for i, c in enumerate(colors))
        lbl = ("<c:dLbls><c:numFmt formatCode=\"" + _attr(fmt) + "\" sourceLinked=\"0\"/><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>"
               + self._txpr(900, INK, True) + "<c:dLblPos val=\"outEnd\"/><c:showLegendKey val=\"0\"/><c:showVal val=\"1\"/>"
               "<c:showCatName val=\"0\"/><c:showSerName val=\"0\"/><c:showPercent val=\"0\"/><c:showBubbleSize val=\"0\"/></c:dLbls>")
        ser = (f"<c:ser><c:idx val=\"0\"/><c:order val=\"0\"/>{self._tx('value', 'B')}"
               f"<c:spPr><a:solidFill><a:srgbClr val=\"{GREEN}\"/></a:solidFill></c:spPr><c:invertIfNegative val=\"0\"/>"
               f"{dpts}{lbl}{self._cat(labels)}{self._val(values, 'B', fmt)}</c:ser>")
        plot = (f"<c:barChart><c:barDir val=\"bar\"/><c:grouping val=\"clustered\"/><c:varyColors val=\"0\"/>{ser}"
                f"<c:gapWidth val=\"55\"/><c:axId val=\"1\"/><c:axId val=\"2\"/></c:barChart>"
                + self._axes("r", "b", 0, vmax, major or (vmax / 5), fmt, cat_reverse=True))
        return self._add(self._space(plot), 380000 + 300000 * len(labels))

    def lines(self, labels, series, vmin=0, vmax=1, major=0.25, fmt="0.0#"):
        """series: [(name, values, colour)] - smooth lines over the beat's timeline."""
        sers = ""
        for i, (nm, vals, col) in enumerate(series):
            sers += (f"<c:ser><c:idx val=\"{i}\"/><c:order val=\"{i}\"/>{self._tx(nm, chr(66 + i))}"
                     f"<c:spPr><a:ln w=\"28575\" cap=\"rnd\"><a:solidFill><a:srgbClr val=\"{col}\"/></a:solidFill><a:round/></a:ln></c:spPr>"
                     f"<c:marker><c:symbol val=\"circle\"/><c:size val=\"4\"/><c:spPr><a:solidFill><a:srgbClr val=\"{col}\"/></a:solidFill>"
                     f"<a:ln><a:noFill/></a:ln></c:spPr></c:marker>{self._cat(labels)}{self._val(vals, chr(66 + i), fmt)}"
                     f"<c:smooth val=\"1\"/></c:ser>")
        plot = (f"<c:lineChart><c:grouping val=\"standard\"/><c:varyColors val=\"0\"/>{sers}<c:marker val=\"1\"/>"
                f"<c:axId val=\"1\"/><c:axId val=\"2\"/></c:lineChart>" + self._axes("b", "r", vmin, vmax, major, fmt))
        return self._add(self._space(plot, legend=True), 2700000)


def _docx(path, body_xml, title, charts):
    doc = ("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
           f"<w:document xmlns:w=\"{NS_W}\" xmlns:r=\"{NS_R}\" xmlns:wp=\"{NS_WP}\" xmlns:a=\"{NS_A}\"><w:body>"
           + body_xml +
           "<w:sectPr><w:footerReference w:type=\"default\" r:id=\"rIdF\"/><w:pgSz w:w=\"11906\" w:h=\"16838\"/>"
           "<w:pgMar w:top=\"900\" w:right=\"1000\" w:bottom=\"900\" w:left=\"1000\" w:header=\"450\" w:footer=\"450\" w:gutter=\"0\"/>"
           + ("<w:bidi/>" if _rtl_doc() else "") + "</w:sectPr></w:body></w:document>")
    fr = "<w:rPr><w:sz w:val=\"16\"/><w:color w:val=\"6B7280\"/></w:rPr>"
    footer = ("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
              f"<w:ftr xmlns:w=\"{NS_W}\">"
              + _p(_run(L("استوديو الموسيقى - تقرير الفريق  |  صفحة "), size=8, color=MUTED),
                   f"<w:r>{fr}<w:fldChar w:fldCharType=\"begin\"/></w:r><w:r>{fr}<w:instrText xml:space=\"preserve\"> PAGE </w:instrText></w:r>"
                   f"<w:r>{fr}<w:fldChar w:fldCharType=\"end\"/></w:r>", align="center", after=0)
              + "</w:ftr>")
    styles = ("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
              f"<w:styles xmlns:w=\"{NS_W}\">"
              f"<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii=\"Arial\" w:hAnsi=\"Arial\" w:cs=\"{_meta()[4]}\""
              + (f" w:eastAsia=\"{_meta()[5]}\"" if _meta()[5] else "") + "/>"
              f"<w:sz w:val=\"21\"/><w:szCs w:val=\"21\"/><w:lang w:val=\"{'en-US' if _rtl_doc() else _meta()[3]}\" w:bidi=\"{_meta()[3] if _rtl_doc() else 'ar-SA'}\"/></w:rPr></w:rPrDefault>"
              "<w:pPrDefault><w:pPr><w:spacing w:after=\"60\"/></w:pPr></w:pPrDefault></w:docDefaults></w:styles>")
    core = ("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
            "<cp:coreProperties xmlns:cp=\"http://schemas.openxmlformats.org/package/2006/metadata/core-properties\" "
            "xmlns:dc=\"http://purl.org/dc/elements/1.1/\"><dc:title>" + escape(title) + "</dc:title>"
            "<dc:creator>MooNxShaDoOW's Beat Lab</dc:creator></cp:coreProperties>")
    ct = ("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
          "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">"
          "<Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/>"
          "<Default Extension=\"xml\" ContentType=\"application/xml\"/>"
          "<Override PartName=\"/word/document.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml\"/>"
          "<Override PartName=\"/word/styles.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml\"/>"
          "<Override PartName=\"/word/footer1.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml\"/>"
          "<Override PartName=\"/docProps/core.xml\" ContentType=\"application/vnd.openxmlformats-package.core-properties+xml\"/>"
          + "".join(f"<Override PartName=\"/word/charts/{fn}\" ContentType=\"application/vnd.openxmlformats-officedocument.drawingml.chart+xml\"/>"
                    for fn, _, _ in charts.parts)
          + "</Types>")
    rels = ("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
            "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">"
            "<Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"word/document.xml\"/>"
            "<Relationship Id=\"rId2\" Type=\"http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties\" Target=\"docProps/core.xml\"/>"
            "</Relationships>")
    doc_rels = ("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
                "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">"
                "<Relationship Id=\"rIdS\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles\" Target=\"styles.xml\"/>"
                "<Relationship Id=\"rIdF\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer\" Target=\"footer1.xml\"/>"
                + "".join(f"<Relationship Id=\"{rid}\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/chart\" "
                          f"Target=\"charts/{fn}\"/>" for fn, rid, _ in charts.parts)
                + "</Relationships>")
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", styles)
        z.writestr("word/footer1.xml", footer)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("docProps/core.xml", core)
        for fn, _, xml in charts.parts:
            z.writestr(f"word/charts/{fn}", xml)
    os.replace(tmp, path)


# ------------------------------------------------------------------ report parsing
def _sections(text):
    out, cur = {"head": [], "critique": []}, "head"
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("=== END OF REPORT"):
            cur = "critique"
            continue
        m = re.match(r"^(\d+b?)\)\s", s)
        if m and cur != "critique":
            cur = m.group(1)
            out[cur] = [s]
            continue
        out.setdefault(cur, []).append(line.rstrip())
    return out


def _role_lines(lines):
    rows = []
    for l in lines[1:]:
        m = re.match(r"^\s*([A-Za-z&/+ ]+?) \(([^)]+)\):\s*(.*)$", l)
        if m:
            rows.append((m.group(1).strip(), m.group(2).strip(), m.group(3).strip()))
        elif l.strip():
            rows.append(("", "", l.strip()))
    return rows


def _goal(line):
    """'OK     Engineer: text' -> (ok, role, text)."""
    ok = line.startswith("OK")
    body = line[6:].strip() if line[:6].strip() in ("OK", "MISSED") else line.strip()
    role, _, txt = body.partition(":")
    if not txt:
        return ok, "", body
    return ok, role.strip(), txt.strip()


def _card(value, label, color):
    return (_p(_run(value, bold=True, size=20, color=color), align="center", after=20)
            + _p(_run(label, size=9, color=MUTED), align="center", after=0))


def _grade_color(v, good=8.0, ok=6.0):
    return GREEN if v >= good else AMBER if v >= ok else RED


def _timeline_json(name, reports_dir):
    """The full 10 s timeline (every section, not only the noted ones) from the studio's JSON report of this take."""
    try:
        cands = sorted(f for f in os.listdir(reports_dir) if f.endswith(f"_{name}.json"))
    except OSError:
        return []
    for fn in reversed(cands):
        try:
            with open(os.path.join(reports_dir, fn), encoding="utf-8") as fh:
                d = json.load(fh)
            tl = (d.get("generation") or {}).get("timeline") or []
            out = []
            for e in tl:
                if isinstance(e, (list, tuple)) and len(e) >= 3 and e[1] is not None:
                    out.append((str(e[0]), float(e[1]), float(e[2]) if e[2] is not None else None))
            if out:
                return out
        except Exception:
            continue
    return []


def _block(text, title):
    """The lines under an UPPERCASE heading of the beat report, up to the next blank-line-separated heading."""
    m = re.search(rf"(?m)^{re.escape(title)}[^\n]*\n((?:[ \t]+.*\n?|- .*\n?|\+ .*\n?|> .*\n?)*)", text)
    return [l for l in (m.group(1).splitlines() if m else []) if l.strip()]


def _beat_body(text, CH):
    """Word layout of a Mode 1 (composed beat) session report: summary, team scores, producer checks, sections,
    the genre DNA, what to fix. The long producer handbook stays in the .txt."""
    B = []
    head = {}
    for l in text.splitlines()[1:20]:
        k, sep, v = l.partition(":")
        if sep and k.strip() and not k.startswith(" ") and len(k) < 40:
            head[k.strip()] = v.strip()
        if not l.strip():
            break
    rows = []
    for key, ar in (("composed", L("التركيب")), ("why", L("ليش طلع كذا")), ("genre DNA", L("سمات النوع")), ("producer checks", L("فحوصات المنتج")),
                    ("signature variant", L("النسخة المميزة")), ("made in", L("مدة الصنع")), ("DJ touches", L("لمسات الدي جي")),
                    ("check", L("الفحص النهائي"))):
        if head.get(key):
            rows.append([_p(_run(ar, bold=True, size=10, color=NAVY), *([] if LANG == "en" else [_run("  " + key, size=7.5, color=MUTED)]), after=0),
                         _p(_run(_ar(head[key]), size=9.5, color=INK), after=0)])
    tag = next((l.strip() for l in text.splitlines()[:20] if l.startswith("producer tag")), "")
    if tag:
        rows.append([_p(_run(L("توقيع المنتج"), bold=True, size=10, color=NAVY), after=0), _p(_run(_ar(tag), size=9.5), after=0)])
    if rows:
        B.append(_heading(L("ملخص البيت"), L("ما صنعه الفريق")))
        B.append(_table(rows, [2600, 7300]))
    # the Researcher (team member #1): what he read, looked up and found (21 Dec - he was missing from the Word copy)
    rsr = [l.strip() for l in _block(text, "THE RESEARCHER")]
    if rsr:
        B.append(_heading(L("الباحث"), L("ما قرأه الباحث وبحث عنه")))
        for it in rsr:
            k, sep, v = it.partition(": ")
            B.append(_p(*(([_run(_ar(k) + ":  ", bold=True, size=9.5, color=NAVY), _run(_ar(v), size=9.5, color=INK)]) if sep and len(k) < 30
                         else [_run(_ar(it), size=9.5, color=INK)]), after=40))
    # the session step by step (21 Dec: "what happened in team session and everything after")
    story = [l.strip() for l in _block(text, "WHAT HAPPENED")]
    if story:
        B.append(_heading(L("ما حدث في الجلسة"), L("خطوة بخطوة")))
        srows = []
        for it in story:
            m = re.match(r"^(\d+)\.\s*([^:]{1,40}):\s*(.*)$", it)
            if m:
                srows.append([_p(_run(m.group(1), bold=True, color=NAVY), align="center", after=0),
                              _p(_run(_ar(m.group(2)), bold=True, size=9.5, color=NAVY), after=0),
                              _p(_run(_ar(m.group(3)), size=9.5, color=INK), after=0)])
        if srows:
            B.append(_table(srows, [600, 2500, 6800]))
    # team scores
    roles, cur = [], None
    for l in _block(text, "THE TEAM"):
        m = re.match(r"^\s{2}([A-Za-z&/ ]+?) (\d+)/10 - (.*)$", l)
        if m:
            cur = [m.group(1).strip(), int(m.group(2)), []]
            roles.append(cur)
        elif cur is not None and l.strip()[:1] in "+->":
            cur[2].append(l.strip())
    if roles:
        avg = sum(r[1] for r in roles) / len(roles)
        rs = sorted(roles, key=lambda x: -x[1])
        B.append(_heading(L("تقييم أعضاء الفريق"), L("ما يقوله كل عضو عن البيت")))
        B.append(_p(_run(f"{avg:.1f}", bold=True, size=26, color=_grade_color(avg)), _run(L("  / 10   متوسط الفريق"), size=11, color=MUTED), after=60))
        B.append(CH.bars([L(ROLE_AR[r[0]]) if r[0] in ROLE_AR else r[0] for r in rs], [r[1] for r in rs], [_grade_color(r[1]) for r in rs], 10, major=2))
        trows = []
        for r_, sc, notes in rs:
            cell = ""
            for n in sorted(notes, key=lambda x: {"-": 0, ">": 1, "+": 2}[x[0]])[:5]:
                mark, col = {"+": ("✓ ", GREEN), "-": ("✗ ", RED), ">": ("→ ", MUTED)}[n[0]]
                cell += _p(_run(mark, color=col, size=9), _run(_ar(n[1:].strip()), size=9, color=INK), after=0)
            trows.append([_p(*_role_runs(r_), after=0), cell,
                          _p(_run(f"{sc}/10", bold=True, size=12, color=_grade_color(sc)), align="center", after=0)])
        B.append(_table(trows, [2400, 6200, 1300], header=[L("العضو"), L("ملاحظاته"), L("الدرجة")]))
    tv = re.search(r"(?m)^TEAM VERDICT .*$", text)
    if tv:
        B.append(_p(_run(re.sub(r"TEAM VERDICT ([\d.]+)/10", L(r"حكم الفريق \1/10"), tv.group(0)), size=9.5, color=MUTED), after=160))
    # producer checks
    chk = [l.strip() for l in _block(text, "PRODUCER CHECKS") if l.strip().startswith(("OK", "MISSED", "FAIL", "FIX"))]
    if chk:
        B.append(_heading(L("فحوصات المنتج"), L("البنية وسمات النوع")))
        crow, fills = [], []
        for l in sorted(chk, key=lambda x: x.startswith("OK")):
            ok = l.startswith("OK")
            st, f_ = _status(ok)
            crow.append([_p(_run(_ar(re.sub(r"^(OK|MISSED|FAIL|FIX)\s+", "", l)), size=10), after=0), st])
            fills.append([None, f_])
        B.append(_table(crow, [8400, 1500], header=[L("الفحص"), L("الحالة")], fills=fills))
    # sections
    secs = [re.match(r"^\s*(\w+)\s+(\d+:\d\d)\s+\((\d+)s\)", l) for l in _block(text, "SECTIONS")]
    secs = [m.groups() for m in secs if m]
    if secs:
        SEC_AR = {"intro": L("المقدمة"), "verse1": L("المقطع 1"), "verse2": L("المقطع 2"), "verse3": L("المقطع 3"), "hook1": L("الكورس 1"),
                  "hook2": L("الكورس 2"), "hook3": L("الكورس 3"), "bridge": L("الجسر"), "prehook": L("ما قبل الكورس"), "outro": L("الخاتمة")}
        B.append(_heading(L("أقسام البيت"), L("أين يبدأ كل قسم وكم يدوم")))
        srow, fills = [], []
        for nm, at, dur in secs:
            hook = nm.startswith("hook")
            srow.append([_p(_run(SEC_AR.get(nm, nm), bold=hook, size=10), _run("  " + nm, size=7.5, color=MUTED), after=0),
                         _p(_run(at, bold=True), align="center", after=0), _p(_run(f"{dur}s"), align="center", after=0)])
            fills.append([AMBER_BG if hook else None, None, None])
        B.append(_table(srow, [5000, 2450, 2450], header=[L("القسم"), L("يبدأ عند"), L("المدة")], fills=fills))
    # genre DNA
    dna = re.search(r"(?ms)^THE GENRE DNA[^\n]*\n(.*?)(?:\n\s*\n|\Z)", text)
    if dna:
        B.append(_heading(L("الحمض النووي للنوع"), L("المرجع الذي يبني عليه الفريق")))
        for l in [x.strip() for x in dna.group(1).splitlines() if x.strip()]:
            k, sep, v = l.partition(":")
            if sep and k in ("defining traits", "avoid", "sources"):
                lab = {"defining traits": L("السمات المميزة"), "avoid": L("تجنّب"), "sources": L("المصادر")}[k]
                B.append(_p(_run(lab + ":  ", bold=True, color=NAVY), _run(_ar(v.strip()), size=9 if k == "sources" else 10)))
            else:
                B.append(_p(_run(_ar(l), size=10, color=INK)))
    # what to fix / what works / next
    for title, ar, mark, col in (("Why it may sound bad", L("ما يحتاج إصلاحاً"), "✗ ", RED), ("What works", L("ما ينجح"), "✓ ", GREEN),
                                 ("Try next", L("الخطوة التالية"), "→ ", MUTED)):
        items = [re.sub(r"^[-+>]\s*", "", l.strip()) for l in _block(text, title)]
        if items:
            B.append(_heading(ar, title))
            for it in items:
                B.append(_p(_run(mark, color=col), _run(_ar(it), size=10, color=INK), after=40))
    return B


def to_word(txt_path, out_dir=WORD_DIR, reports_dir=REPORTS, lang=None):
    """Write the Word copy of one session report in the user's language (lang= overrides); returns its path.
    The .txt is only read."""
    global LANG
    LANG = _i18n.lang_code(lang) if lang else report_language()
    with open(txt_path, encoding="utf-8") as fh:
        text = fh.read()
    sec = _sections(text)
    name = os.path.splitext(os.path.basename(txt_path))[0]
    is_remix = "Mode 2" in text[:200] or "(Remix" in text[:200]   # older reports said Mode 2A / 2B
    when = time.strftime("%Y-%m-%d  %I:%M %p", time.localtime(os.path.getmtime(txt_path)))
    CH = _Charts()
    B = []

    # ---- title band
    band = (_p(_run(L("تقرير جلسة الاستوديو"), bold=True, size=22, color="FFFFFF"), after=40)
            + _p(_run(L("ريمكس") if is_remix else L("بيت جديد"), size=10, color="C7D2FE"), _run("  •  ", size=10, color="C7D2FE"),
                 _run(when, size=10, color="C7D2FE"), after=40)
            + _p(_run(name, size=9.5, color="E0E7FF"), after=0))
    B.append(_table([[band]], [PAGE_W], zebra=False, lines=False, fills=[[NAVY]]))

    # ---- score cards
    crit = "\n".join(sec.get("critique") or [])
    cards = []
    m = re.search(r"CRITIQUE (\w+) \((\d+)/10\)", crit) or re.search(r"(?m)^CRITIQUE (\w+) \((\d+)/10\)", text)
    if m:
        v = int(m.group(2))
        word = {"GOOD": L("جيد"), "WEAK": L("متوسط"), "BAD": L("ضعيف")}.get(m.group(1), m.group(1))
        cards.append((f"{v}/10", L("الحكم: {word}").format(word=word), _grade_color(v)))
    m = re.search(r"TEAM VERDICT ([\d.]+)/10", text)
    if m:
        cards.append((f"{float(m.group(1)):g}", L("تقييم الفريق"), _grade_color(float(m.group(1)))))
    hq = re.search(r"Head of Quality: ([\d.]+)/10(?: - biggest fix: (.*))?", text)
    if hq:
        cards.append((f"{float(hq.group(1)):g}", L("رأي Beat Lab نفسه"), _grade_color(float(hq.group(1)))))
    m = re.search(r"similarity to the reference: (\d+)%", text)
    if m:
        v = int(m.group(1))
        cards.append((f"{v}%", L("التشابه مع المرجع"), GREEN if v >= 60 else AMBER if v >= 40 else RED))
    if cards:
        w = PAGE_W // len(cards)
        B.append(_table([[_card(*c) for c in cards]], [w] * len(cards), zebra=False, lines=False, fills=[[CARD] * len(cards)]))
    if hq:   # the score never stands without its weakest point
        B.append(_p(*([_run(L("أضعف نقطة:  "), bold=True, color=NAVY), _run(_ar(hq.group(2).strip()), color=INK)] if hq.group(2) else [_run(L("ما فيه نقطة ضعف مهمة"), color=INK)]), after=120))
    mh = re.search(r"Hook1@(\d+)s_Hook2@(\d+)s", name)
    if mh:
        h1, h2 = int(mh.group(1)), int(mh.group(2))
        B.append(_p(_run(L("الكورس:  "), bold=True, color=NAVY), _run(f"{h1 // 60}:{h1 % 60:02d}  /  {h2 // 60}:{h2 % 60:02d}"), after=160))

    if not is_remix and not sec.get("5"):   # a composed beat's session report has its own layout (no numbered sections)
        B += _beat_body(text, CH)
    # ---- 5: team scores - chart + notes table
    roles = []
    for l in (sec.get("5") or [])[1:]:
        m = re.match(r"^\s*(.+?) (\d+)/10:\s*$", l)
        if m:
            roles.append([m.group(1), int(m.group(2)), []])
        elif roles and l.strip():
            roles[-1][2].append(l.strip())
    if roles:
        avg = sum(r[1] for r in roles) / len(roles)
        rs = sorted(roles, key=lambda x: -x[1])
        B.append(_heading(L("تقييم أعضاء الفريق"), L("ما يقوله كل عضو عن العمل النهائي")))
        B.append(_p(_run(f"{avg:.1f}", bold=True, size=26, color=_grade_color(avg)), _run(L("  / 10   متوسط الفريق"), size=11, color=MUTED),
                    after=60))
        # chart labels in English: some viewers can't join Arabic letters inside a chart (the title above is Arabic)
        B.append(CH.bars([L(ROLE_AR[r[0]]) if r[0] in ROLE_AR else r[0] for r in rs], [r[1] for r in rs], [_grade_color(r[1]) for r in rs], 10, major=2))
        rows = []
        for r_, sc, notes in rs:
            cell = ""
            for n in notes[:4]:
                kind, _, t_ = n.partition(":")
                mark, col = {"likes": ("✓ ", GREEN), "problem": ("✗ ", RED)}.get(kind.strip(), ("→ ", MUTED))
                cell += _p(_run(mark, color=col, size=9), _run(_ar(t_.strip()), size=9, color=INK), after=0)
            rows.append([_p(*_role_runs(r_), after=0), cell,
                         _p(_run(f"{sc}/10", bold=True, size=12, color=_grade_color(sc)), align="center", after=0)])
        B.append(_table(rows, [2400, 6200, 1300], header=[L("العضو"), L("ملاحظاته"), L("الدرجة")]))
    v = [l.strip() for l in (sec.get("6") or []) if l.strip()]
    if v:
        txt = re.sub(r"^6\)\s*", "", v[0])
        txt = re.sub(r"TEAM VERDICT ([\d.]+)/10", L(r"حكم الفريق \1/10"), txt)
        B.append(_p(_run(txt, size=9.5, color=MUTED), after=160))

    # ---- 4 + 4b: goals and specialists with a status column (+ the instrument chart)
    for key, title, sub in (("4", L("الخطة مقابل النتيجة"), L("كل هدف خطط له الفريق، مقاساً بعد الإنتاج")),
                            ("4b", L("المختصون"), L("المنسق، أخصائي الآلات، مطابق المرجع، رئيس الجودة"))):
        lines = [l.strip() for l in (sec.get(key) or [])[1:] if l.strip()]
        if not lines:
            continue
        B.append(_heading(title, sub))
        if key == "4b":   # how much of the beat each signature instrument plays in
            ins = [(mm.group(1), int(mm.group(2))) for mm in (re.search(r"Instrument Specialist: (.+?) heard in (\d+)%", l) for l in lines) if mm]
            if ins:
                B.append(_p(_run(L("حضور الآلات المميزة للنوع (% من مقاطع البيت)"), bold=True, size=10, color=INK), after=0))
                B.append(CH.bars([n for n, _ in ins], [p / 100.0 for _, p in ins],   # fractions + the standard 0% format
                                 [GREEN if p >= 60 else AMBER if p >= 30 else RED for _, p in ins], 1, fmt="0%", major=0.2))
        rows, fills, notes = [], [], []
        for l in sorted(lines, key=lambda x: x.startswith("OK")):   # what's missing first
            if not l.startswith(("OK", "MISSED")):
                notes.append(l)
                continue
            ok, role, txt = _goal(l)
            st, f_ = _status(ok)
            rows.append([_p(*_role_runs(role), after=0), _p(_run(_ar(txt), size=10), after=0), st])
            fills.append([None, None, f_])
        if rows:
            B.append(_table(rows, [2600, 5900, 1400], header=[L("العضو"), L("الهدف والنتيجة"), L("الحالة")], fills=fills))
        for l in notes:
            if l.startswith("Head of Quality"):
                continue
            role, _, txt = l.partition(":")
            B.append(_p(*_role_runs(role), _run(":  "), _run(_ar(txt.strip()))))

    # ---- 3b: detailed listen - chart over the whole beat, then the noted sections
    full = _timeline_json(name, reports_dir)
    tl = []
    for l in (sec.get("3b") or [])[1:]:
        m = re.match(r"^\s*(\d+:\d\d)\s+clarity ([\d.]+)\s+drums ([\d.]+)(?:\s+instruments (\d+)%)?\s*-\s*(.*)$", l)
        if m:
            tl.append(m.groups())
    if full or tl:
        B.append(_heading(L("الاستماع التفصيلي"), L("كل 10 ثوانٍ كما سمعها الفريق")))
        pts = full or [(t_, float(cl), float(dr)) for t_, cl, dr, _, _ in tl]
        if len(pts) >= 3:
            B.append(_p(_run(L("الوضوح (Clarity) وقوة الطبول (Drum punch) عبر البيت - من 0 إلى 1"), bold=True, size=10, color=INK), after=0))
            B.append(CH.lines([p[0] for p in pts], [(L("الوضوح"), [p[1] for p in pts], GREEN),
                                                    (L("الطبول"), [p[2] for p in pts], BLUE)]))
        if tl:
            rows, fills = [], []
            for t_, cl, dr, ins, note in tl:
                c = float(cl)
                cf = GREEN_BG if c >= 0.7 else AMBER_BG if c >= 0.5 else RED_BG
                cc = GREEN if c >= 0.7 else AMBER if c >= 0.5 else RED
                ncell = ""
                for part in [x.strip() for x in note.split(";") if x.strip()]:
                    role, _, txt = part.partition(":")
                    if txt:
                        ncell += _p(_run((L(ROLE_AR[role.strip()]) if role.strip() in ROLE_AR else role.strip()) + ": ", bold=True, size=9, color=NAVY),
                                    _run(_ar(txt.strip()), size=9, color=INK), after=0)
                    else:
                        ncell += _p(_run(_ar(part), size=9, color=MUTED), after=0)
                rows.append([_p(_run(t_, bold=True), align="center", after=0), _p(_run(cl, bold=True, color=cc), align="center", after=0),
                             _p(_run(dr), align="center", after=0), _p(_run(f"{ins}%" if ins else "-"), align="center", after=0), ncell])
                fills.append([None, cf, None, None, None])
            B.append(_table(rows, [900, 1000, 1000, 1000, 6000], header=[L("الوقت"), L("الوضوح"), L("الطبول"), L("الآلات"), L("ملاحظات الفريق")],
                            fills=fills))

    # ---- 1-3: meeting, build, review
    for key, title, sub in (("1", L("اجتماع الفريق"), L("خطة كل عضو قبل الإنتاج")), ("2", L("البناء"), L("ما نفذه الفريق خطوة بخطوة")),
                            ("3", L("مراجعة الفريق قبل التسليم"), L("من اعترض، وكيف عولج"))):
        rows_ = _role_lines(sec.get(key) or [])
        if not rows_:
            continue
        B.append(_heading(title, sub))
        rows = []
        for r_, a_, t_ in rows_:
            rows.append([_p(*_role_runs(r_, size=10), after=0) if r_ else _p(_run(""), after=0),
                         _p(_run(L(ACTION_AR[a_]) if a_ in ACTION_AR else a_, size=9.5, color=MUTED), align="center", after=0),
                         _p(_run(_ar(t_), size=9.5, color=INK), after=0)])
        B.append(_table(rows, [2500, 1100, 6300], header=[L("العضو"), L("الإجراء"), L("التفاصيل")]))

    B.append(_p(_run(L("بعض التفاصيل التقنية بالإنجليزية كما كتبها الفريق. النسخة النصية الكاملة:") + " ", size=8, color=MUTED),
                _run(os.path.basename(txt_path), size=8, color=MUTED), align="center", before=200, after=0))
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, name + ".docx")
    _docx(out, "".join(B), name, CH)
    return out


def convert_all(src=SESSIONS, out_dir=WORD_DIR, redo=False, lang=None):
    done = 0
    for fn in sorted(os.listdir(src)):
        if fn.lower().endswith(".txt") and (redo or not os.path.exists(os.path.join(out_dir, fn[:-4] + ".docx"))):
            try:
                to_word(os.path.join(src, fn), out_dir, lang=lang)
                done += 1
            except Exception as e:
                print(f"skipped {fn}: {e}")
    return done


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--redo"]
    if args:
        print(to_word(args[0]))
    else:
        print(f"{convert_all(redo='--redo' in sys.argv)} Word report(s) written to {WORD_DIR}")
