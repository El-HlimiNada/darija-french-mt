"""Very common expressions that cannot be translated word by word.

The model learned from only 8,040 pairs and some everyday expressions are not in them
(for example توحشتك, "tu me manques"). We look here first, then we ask the model.
"""
import re

TO_FRENCH = {
    "Tu me manques": "توحشتك|تواحشتك|تواهشتك|توهشتك|توحشناك",
    "Tu me manques beaucoup": "توحشتك بزاف|تواحشتك بزاف|تواهشتك بزاف|توهشتك بزاف",
    "Je t'ai manqué ?": "توحشتيني|واش توحشتيني",
    "Bon appétit": "بصحتك|بالصحة|بصحة|بالصحة والراحة|شهية طيبة",
    "À tes souhaits": "يرحمك الله",
    "Merci, que Dieu te garde": "الله يخليك ليا",
    "S'il te plaît": "عافاك|عفاك|الله يخليك",
    "Bravo, que Dieu te bénisse": "تبارك الله عليك",
    "Bon rétablissement": "الله يشافيك|الله يشافي|بالشفا",
    "Toutes mes condoléances": "البركة فراسك|لبركة فراسك|البركة ف راسك|عظم الله اجرك",
    "Bonne nuit": "تصبح على خير|تصبحي على خير|تصبحو على خير|ليلة سعيدة|ليلا سعيدا",
    "Bonjour": "صباح الخير|صباح لخير",
    "Bonsoir": "مساء الخير|مسا لخير|مسا الخير",
    "Bonjour, ça va ?": "صباح الخير كيداير|صباح لخير كيداير|صباح الخير كي داير|صباح الخير كي دايرة",
    "Salut": "سلام|السلام|اهلا",
    "Que la paix soit sur vous": "السلام عليكم|سلام عليكم",
    "Ça va ?": "لاباس|لا باس|لاباس عليك|لا باس عليك|كلشي مزيان|كي داير|كيداير|كي دايرة|كيدايرة|كيف داير|كيف دايرة|كيدايرا",
    "Bonne fête": "عيد مبارك سعيد|عيد مبارك|عواشر مبروكة|عواشر مبروكا",
    "Je suis fatigué": "عيان|راني عيان|انا عيان|عييت|انا عييت",
    "Je suis fatiguée": "عيانة|راني عيانة|انا عيانة|عيانا|راني عيانا|انا عيانا",
    "Je suis très fatigué": "راني عيان بزاف|انا عيان بزاف|عيان بزاف|عييت بزاف",
    "Je suis très fatiguée": "راني عيانة بزاف|انا عيانة بزاف|عيانة بزاف|راني عيانا بزاف",
    "J'ai sommeil": "فيا النعاس|فيا نعاس|جاني النعاس",
    "J'ai soif": "فيا العطش|فيا لعطش",
    "Je ne me sens pas bien": "ما فيا ما|مافيا ما|ما فيا ما يدار",
    "Attends un peu": "بلاتي|بلاتي شوية|تسنى شوية|تسنا شوية|تسنا شوييا",
    "Allez, on y va": "يالاه|يلاه|يلا|يالله",
    "Quelle honte": "حشومة|حشوما|هشوما|هشومة",
    "J'arrive": "هاني جاي|هاني جاية|هاني جايا|راني جاي|راني جاية",
    "Où es-tu ?": "فين نتي|فين نتا|فين انت|فينك|فين راك|فين راكي",
    "Félicitations": "مبروك|مبروك عليك|الف مبروك",
}

TO_DARIJA = {
    "توحشتك": "tu me manques|vous me manquez",
    "توحشتك بزاف": "tu me manques beaucoup|tu me manques tellement|tu me manques trop",
    "بصحتك": "bon appétit",
    "تصبح على خير": "bonne nuit",
    "كي داير؟": "ça va|comment vas-tu|comment ça va|tu vas bien",
    "أنا عيانة": "je suis fatiguée",
    "أنا عيان": "je suis fatigué",
    "أنا عيانة بزاف": "je suis très fatiguée",
    "أنا عيان بزاف": "je suis très fatigué",
    "هاني جاي": "j'arrive",
    "شكرا بزاف": "merci beaucoup",
    "البركة فراسك": "toutes mes condoléances|mes condoléances",
    "الله يشافيك": "bon rétablissement",
    "عيد مبارك سعيد": "bonne fête",
}


def key(text):
    """Same key for small spelling differences: harakat, hamza, punctuation, capital letters."""
    text = re.sub(r"[\u064B-\u0652\u0670\u0640]", "", text.lower().replace("’", "'"))
    text = re.sub(r"[أإآ]", "ا", text).replace("ى", "ي").replace("ة", "ه")
    return " ".join(re.sub(r"[^\w\s'-]", " ", text).split())


def _index(table):
    return {key(source): target for target, sources in table.items() for source in sources.split("|")}


_FRENCH, _DARIJA = _index(TO_FRENCH), _index(TO_DARIJA)


def lookup(text, to_french=True):
    return (_FRENCH if to_french else _DARIJA).get(key(text))
