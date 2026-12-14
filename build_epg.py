#!/usr/bin/env python3
"""Vyrobí epg.xml.gz pre apku z Open-EPG (open-epg.com): slovakia.xml.gz + czech.xml.gz.
Kanály sa párujú podľa NÁZVU (aj ID) kanála. ID kanála vo výstupe = presný názov programu z names.txt.
Pri každom behu sa zapíše aj kanaly_open_epg.txt (zoznam všetkého, čo zdroj ponúka)."""
import gzip, re, unicodedata
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

FILES = [("guide.xml.gz", "g"), ("slovakia.xml.gz", "sk"), ("czech.xml.gz", "cz")]  # tvoj guide + celé SK a CZ
NAMES = "names.txt"
OUT = "epg.xml.gz"
REPORT = "kanaly_open_epg.txt"
HOURS_BACK, HOURS_AHEAD = 6, 96

# Ručné doplnenie: názov v apke -> názvy/ID v zdroji (aj viac), ak sa nezhodujú samy
ALIAS = {
 "Jednotka": ["STVR 1", "Jednotka", "RTVS 1", "STV1"], "Dvojka": ["STVR 2", "Dvojka", "RTVS 2", "STV2"],
 "TV JOJ": ["JOJ", "TV JOJ"], "JOJ Plus": ["JOJ Plus", "Plus"], "JOJ Krimi": ["WAU", "JOJ Krimi"], "JOJ WAU": ["WAU", "JOJ WAU"],
 "JOJ Family": ["JOJ Family"], "JOJ Cinema": ["JOJ Cinema"], "JOJ Šport": ["JOJ Sport", "JOJ Šport"], "JOJ24": ["JOJ 24", "JOJ24"],
 "Dajto": ["Dajto"], "Markíza": ["Markiza", "Markíza"], "Markíza Krimi": ["Markiza Krimi", "Markíza Krimi"],
 "Markíza Klasik": ["Markiza Klasik", "Markíza Klasik"], "Doma": ["Doma"], "Markíza International": ["Markiza International"],
 "Prima SK": ["Prima SK"], "Prima Cool SK": ["Prima Cool SK"], "Prima Krimi SK": ["Prima Krimi SK"], "Prima Love SK": ["Prima Love SK"],
 "ČT1": ["CT1", "ČT1", "CT 1"], "ČT2": ["CT2", "ČT2", "CT 2"], "CT24": ["CT24", "ČT24", "CT 24"], "CT Decko": ["CT D", "ČT :D", "CT Decko", "ČT Déčko"],
 "Nova HD": ["Nova AD"], "Nova Cinema": ["Nova Cinema"], "Nova Action HD": ["Nova Action"], "Nova Fun HD": ["Nova Fun"],
 "Nova Lady HD": ["Nova Lady"], "Nova Krimi": ["Nova Krimi", "Nova Gold"], "Nova International": ["Nova International"],
 "Prima CZ": ["Prima AD"], "Prima Cool CZ": ["Prima Cool"], "Prima Krimi CZ": ["Prima Krimi"], "Prima Love CZ": ["Prima Love"],
 "Prima Max": ["Prima Max"], "Prima Show": ["Prima Show"], "Prima Star": ["Prima Star"], "Prima Zoom": ["Prima Zoom"],
 "AMC": ["AMC"], "AXN": ["AXN"], "AXN Black": ["AXN Black"], "AXN White": ["AXN White"],
 "HBO": ["HBO"], "HBO 2": ["HBO 2", "HBO2"], "HBO 3": ["HBO 3", "HBO3"], "Cinemax": ["Cinemax"], "Cinemax 2": ["Cinemax 2"],
 "Filmbox": ["FILMBOX+ One"], "Markíza +1": ["Markíza +1"], "Film+": ["Film+", "Film Plus"], "Barrandov Krimi": ["Barrandov Krimi"], "Kino Barrandov": ["Kino Barrandov"],
 "TV Barrandov": ["TV Barrandov", "Barrandov"], "Warner TV": ["Warner TV"], "Televize Seznam": ["Televize Seznam", "Seznam TV"],
 "Cartoon Network CEE Czech Republic": ["Cartoon Network"], "Cartoonito CEE Czechia": ["Cartoonito"], "Disney Channel": ["Disney Channel"],
 "Minimax": ["Minimax"], "Nick Jr.": ["Nick Jr"], "Nickelodeon": ["Nickelodeon"], "Nicktoons": ["Nicktoons"],
 "History": ["History"], "History2": ["History 2", "History2"], "Investigation Discovery": ["Investigation Discovery", "ID"],
 "National Geographic": ["National Geographic", "Nat Geo"], "Nat Geo Wild": ["National Geographic Wild", "Nat Geo Wild"],
 "Travel Channel": ["Travel Channel"], "Travelxp": ["Travelxp"], "Viasat Explore": ["Viasat Explore"], "Viasat History": ["Viasat History"],
 "Viasat Nature": ["Viasat Nature"], "Animal Planet": ["Animal Planet"], "Spektrum": ["Spektrum"], "Spektrum Home": ["Spektrum Home"],
 "TLC": ["TLC"], "TV Lux (Slovakia)": ["TV Lux", "Lux"], "TV Noe": ["TV Noe", "Noe"], "TV Noe+": ["TV Noe+", "Noe+"], "TV NRSR": ["TV NRSR", "NR SR"],
 "Music Box Classic": ["Music Box Classic"], "Music Box Dance": ["Music Box Dance"], "Music Box Hits": ["Music Box Hits"],
 "Music Box Sexy": ["Music Box Sexy"], "Ocko": ["Ocko", "Óčko"], "Ocko Black": ["Ocko Black", "Óčko Black"], "Ocko Expres": ["Ocko Expres", "Óčko Expres"],
 "Ocko Gold": ["Ocko Gold", "Óčko Gold"], "Ocko Star": ["Ocko Star", "Óčko Star"], "Retro Music TV": ["Retro Music", "Retro Music TV"],
 "Senzi": ["Senzi"], "Slager Muzika": ["Slager Muzika", "Šlágr Muzika"], "Slager Original": ["Slager Original", "Šlágr Originál"],
 "Eurosport 1": ["Eurosport 1", "Eurosport"], "Eurosport 2": ["Eurosport 2"], "Eurosport 4K Czechia": ["Eurosport 1"],
 "Sport (Slovakia)": ["STVR Sport", "RTVS Sport", "Sport"], "Sport1": ["Sport 1", "Sport1"], "Sport2": ["Sport 2", "Sport2"],
 ":24": ["STVR 24", "RTVS 24", ":24"], "CNN Prima News": ["CNN Prima News"], "CT Sport": ["CT Sport", "ČT Sport"], "ČT24": ["CT24", "ČT24"],
 "TA3": ["TA3", "TA 3"], "CS History": ["CS History"], "CS Mystery": ["CS Mystery"], "CS Film": ["CS Film"],
 "Turbo TV": ["Turbo TV", "Turbo"], "Story4 Czechia": ["Story 4", "Story4"], "Viasat Epic Drama Czechia": ["Epic Drama", "Viasat Epic Drama"],
 "FILMBOX+ Love & Crime": ["FILMBOX+ loveAndcrime"], "Investigation Discovery (Czech Republic)": ["ID"],
 "ducktv PLUS": ["Duck TV", "ducktv"], "Discovery": ["Discovery Channel", "Discovery"],
}


def norm(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)
    s = re.sub(r"\b(czech republic|czechia|slovakia|central europe|cee|europe)\b", "", s)
    s = re.sub(r"\b(hd|fhd|uhd|sd|4k)\b", "", s)
    return re.sub(r"[^a-z0-9+]", "", s)


def parse_time(s):
    m = re.match(r"(\d{14})\s*([+-]\d{4})?", s)
    dt = datetime.strptime(m.group(1), "%Y%m%d%H%M%S")
    off = m.group(2) or "+0000"
    sign = 1 if off[0] == "+" else -1
    tz = timezone(sign * timedelta(hours=int(off[1:3]), minutes=int(off[3:5])))
    return dt.replace(tzinfo=tz)

def clean(rows):
    """Odstráni duplicity a prekryvy v zdroji: rovnaký začiatok -> ponechá podrobnejší názov; prekryv -> skráti predošlú reláciu."""
    out = []
    for st, sp, t, d in sorted(rows, key=lambda x: (x[0], x[1])):
        if sp <= st:
            continue
        if out:
            lst, lsp, lt, ld = out[-1]
            if st == lst:
                if (len(t), sp) > (len(lt), lsp):
                    out[-1] = (st, sp, t, d)
                continue
            if st < lsp:
                out[-1] = (lst, st, lt, ld)
        out.append((st, sp, t, d))
    return out



def load(path, tag, lo, hi, chans, progs):
    with gzip.open(path, "rb") as f:
        for _, el in ET.iterparse(f, events=("end",)):
            if el.tag == "channel":
                cid = el.get("id")
                chans[(tag, cid)] = [d.text for d in el.findall("display-name") if d.text] + [cid]
                el.clear()
            elif el.tag == "programme":
                cid = (tag, el.get("channel"))
                try:
                    st, sp = parse_time(el.get("start")), parse_time(el.get("stop"))
                except Exception:
                    el.clear(); continue
                if sp > lo and st < hi:
                    t = (el.findtext("title") or "").strip()
                    if t.lower() not in ("", "no data", "žiadne dáta", "bez dat"):
                        progs.setdefault(cid, []).append((st, sp, t, (el.findtext("desc") or "")[:300]))
                el.clear()


def main():
    names = [l.strip() for l in open(NAMES, encoding="utf-8") if l.strip()]
    now = datetime.now(timezone.utc)
    lo, hi = now - timedelta(hours=HOURS_BACK), now + timedelta(hours=HOURS_AHEAD)
    chans, progs = {}, {}
    import os
    for path, tag in FILES:
        if not os.path.exists(path):
            print("Chýba súbor", path); continue
        load(path, tag, lo, hi, chans, progs)
        print("%s: kanálov celkom %d, s programom %d" % (path, sum(1 for k in chans if k[0] == tag), sum(1 for k in progs if k[0] == tag)), flush=True)
    index = {}  # normalizovaný názov -> zoznam kľúčov kanála
    for key, labels in chans.items():
        for lab in labels:
            n = norm(lab)
            index.setdefault(n, set()).add(key)
            for suf in ("cz", "sk"):  # názvy v Open-EPG majú príponu .cz / .sk
                if n.endswith(suf) and len(n) > 4:
                    index.setdefault(n[:-len(suf)], set()).add(key)
    with open(REPORT, "w", encoding="utf-8") as r:
        for key, labels in sorted(chans.items()):
            r.write("%s | %s | %s | programov: %d\n" % (key[0], key[1], " / ".join(labels[:-1]), len(progs.get(key, []))))
    root = ET.Element("tv", {"generated": now.strftime("%Y-%m-%d %H:%M UTC")})
    ok, miss = 0, []
    for name in names:
        variants = [name] + ALIAS.get(name, [])
        cands = set()
        for v in variants:
            cands |= index.get(norm(v), set())
        cands = [c for c in cands if progs.get(c)]
        if not cands:
            miss.append(name); continue
        best = max(cands, key=lambda c: (max(x[1] for x in progs[c]), len(progs[c])))
        ok += 1
        ET.SubElement(root, "channel", {"id": name})
        for st, sp, t, d in clean(progs[best]):
            p = ET.SubElement(root, "programme", {
                "start": st.astimezone(timezone.utc).strftime("%Y%m%d%H%M%S +0000"),
                "stop": sp.astimezone(timezone.utc).strftime("%Y%m%d%H%M%S +0000"), "channel": name})
            ET.SubElement(p, "title").text = t
            if d: ET.SubElement(p, "desc").text = d
    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    with gzip.open(OUT, "wb") as g:
        g.write(data)
    print("Hotovo: %d z %d programov má EPG (%d kB)" % (ok, len(names), len(data) // 1024))
    if miss:
        print("BEZ EPG:", ", ".join(miss))
    if ok < 20:
        raise SystemExit("Priveľa chýbajúcich kanálov – EPG sa neprepíše")


if __name__ == "__main__":
    main()
