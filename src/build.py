#!/usr/bin/env python3
import json, re, random, sys, os

import genanki

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "chinois_duolingo_s6_ordre_des_mots.apkg")

MODEL_ID = 1607392319
BASE_DECK_ID = 2059400110
FIELDS = ["Thème", "Français", "Mots", "Réponse", "Alternatives", "Nouveau mot", "Pinyin", "Sens", "Audio"]

PUNCT = "，。！？、：；“”‘’\"'()（）,.!?;:…—·-"

def norm(s):
    return "".join(ch for ch in s if not ch.isspace() and ch not in PUNCT)

CSS = """
.card { font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
        font-size: 20px; text-align: center; color: #1f2937; background: #f4f7fa; }
.theme { color: #6b7280; font-size: 13px; margin-bottom: 6px; }
.fr { font-size: 22px; font-weight: 600; margin-bottom: 10px; line-height: 1.35; }
.newword { font-size: 15px; background: #fff7e0; border: 1px solid #f0e0a0;
           border-radius: 8px; padding: 5px 10px; display: inline-block; margin-bottom: 12px; }
.newword b { color: #b45309; }
.zone { min-height: 48px; border: 1px solid #d7dee6; border-radius: 10px; background: #ffffff;
        padding: 6px; margin: 6px auto; max-width: 600px;
        display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; align-items: center; }
#answer-area { background: #eef4fa; }
.placeholder { color: #9ca3af; font-size: 15px; }
.chip { font-size: 20px; padding: 8px 14px; border-radius: 8px; border: 1px solid #b9c6d2;
        background: #eef4fa; cursor: pointer; font-family: inherit; }
.chip:active { background: #dbe9f7; }
.btns { margin: 12px 0 4px 0; }
.btns button { font-size: 15px; padding: 7px 14px; margin: 0 4px; border-radius: 8px;
        border: 1px solid #b9c6d2; background: #ffffff; cursor: pointer; font-family: inherit; }
#btn-check { background: #1a7f37; color: #fff; border-color: #1a7f37; }
#btn-reveal { color: #6b7280; }
#fb { min-height: 24px; font-weight: 600; }
#fb.good { color: #1a7f37; }
#fb.bad { color: #c0392b; }
#reveal-box { display: none; margin: 8px auto; max-width: 600px; font-size: 20px;
        background: #eef4fa; border-radius: 8px; padding: 8px; }
#reveal-box.shown { display: block; }
.ans { font-size: 24px; font-weight: 700; margin-top: 8px; line-height: 1.4; }
.alt { font-size: 15px; color: #4b5563; margin-top: 8px; }
.nw { margin-top: 12px; font-size: 16px; }
.nw .pin { color: #0a7d6b; }
.audio { margin-top: 10px; }
"""

QFMT = """\
<div class="theme">{{Thème}}</div>
<div class="fr">{{Français}}</div>
<div class="newword"><b>{{Nouveau mot}}</b> <span style="color:#0a7d6b;font-style:italic">{{Pinyin}}</span> — {{Sens}}</div>
<div id="data" style="display:none">{{Mots}}§{{Réponse}}§{{Alternatives}}</div>
<div id="answer-area" class="zone"><span class="placeholder" id="ph">Touche les mots dans le bon ordre…</span></div>
<div id="pool" class="zone"></div>
<div class="btns">
  <button id="btn-check" type="button">Vérifier</button>
  <button id="btn-reset" type="button">Recommencer</button>
  <button id="btn-reveal" type="button">Révéler</button>
</div>
<div id="fb"></div>
<div id="reveal-box"></div>
{{#Audio}}<div class="audio">{{Audio}}</div>{{/Audio}}
<script>
(function () {
  var data = document.getElementById('data').textContent.split('§');
  var tokens = data[0].trim().split(/\\s+/).filter(function (t) { return t.length > 0; });
  var rep = data[1];
  var alts = data[2].split(';').map(function (s) { return s.trim(); }).filter(function (s) { return s.length > 0; });
  var PUNCT = '，。！？、：；“”‘’“”"\\'()（）,.!?;:…—·-';
  function norm(s) {
    var out = '';
    for (var i = 0; i < s.length; i++) {
      var ch = s.charAt(i);
      if (/\\s/.test(ch) || PUNCT.indexOf(ch) >= 0) continue;
      out += ch;
    }
    return out;
  }
  var target = [norm(rep)].concat(alts.map(norm));
  var pool = document.getElementById('pool');
  var ans = document.getElementById('answer-area');
  var fb = document.getElementById('fb');
  var ph = document.getElementById('ph');
  var box = document.getElementById('reveal-box');
  var chosen = [];
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function makeChip(t) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'chip';
    b.textContent = t;
    b.onclick = function () {
      if (b.parentNode === pool) {
        pool.removeChild(b);
        ans.appendChild(b);
        chosen.push(b);
      } else {
        ans.removeChild(b);
        pool.appendChild(b);
        chosen.splice(chosen.indexOf(b), 1);
      }
      ph.style.display = (chosen.length === 0) ? '' : 'none';
    };
    return b;
  }
  var chips = shuffle(tokens.map(makeChip));
  chips.forEach(function (c) { pool.appendChild(c); });
  document.getElementById('btn-check').onclick = function () {
    if (chosen.length !== tokens.length) {
      fb.textContent = 'Complète d’abord la phrase.';
      fb.className = 'bad';
      return;
    }
    var cur = chosen.map(function (c) { return c.textContent; }).join('');
    if (target.indexOf(norm(cur)) >= 0) {
      fb.textContent = 'Correct !';
      fb.className = 'good';
    } else {
      fb.textContent = 'Pas encore — vérifie l’ordre.';
      fb.className = 'bad';
    }
  };
  document.getElementById('btn-reset').onclick = function () {
    chosen.slice().forEach(function (c) {
      ans.removeChild(c);
      pool.appendChild(c);
    });
    chosen = [];
    fb.textContent = '';
    fb.className = '';
    ph.style.display = '';
  };
  document.getElementById('btn-reveal').onclick = function () {
    box.textContent = rep;
    box.className = 'shown';
  };
})();
</script>
"""

AFMT = """\
<div class="theme">{{Thème}}</div>
<div class="fr">{{Français}}</div>
<div class="ans">{{Réponse}}</div>
{{#Alternatives}}<div class="alt">Autres ordres possibles : {{Alternatives}}</div>{{/Alternatives}}
<div class="nw">{{Nouveau mot}} <span class="pin">{{Pinyin}}</span> — {{Sens}}</div>
{{#Audio}}{{Audio}}{{/Audio}}
"""

def main():
    with open(os.path.join(HERE, "unit_names.json"), encoding="utf-8") as f:
        names = {int(k): v for k, v in json.load(f).items()}

    entries = []
    for fn in ["data_01_10.json", "data_11_20.json", "data_21_30.json", "data_31_40.json"]:
        with open(os.path.join(HERE, fn), encoding="utf-8") as f:
            entries.extend(json.load(f))

    errors, warnings = [], []
    seen_pairs = set()
    for e in entries:
        key = (e["u"], norm(e["rep"]))
        if key in seen_pairs:
            errors.append(f"U{e['u']}: doublon « {e['rep']} »")
        seen_pairs.add(key)
        joined = "".join(e["mots"])
        if joined != norm(e["rep"]):
            errors.append(f"U{e['u']}: mots/réponse incohérents — {joined} vs {e['rep']}")
        ref = sorted(norm(e["rep"]))
        for a in e["alt"]:
            if sorted(norm(a)) != ref:
                warnings.append(f"U{e['u']}: alternative pas une permutation exacte — {a}")
        for fld in ("fr", "rep", "new", "pin", "sens"):
            if not e.get(fld):
                errors.append(f"U{e['u']}: champ {fld} vide")
        if len(e["mots"]) < 3:
            warnings.append(f"U{e['u']}: phrase très courte ({e['rep']})")

    if errors:
        print("ERREURS:")
        for x in errors:
            print(" -", x)
        sys.exit(1)
    for w in warnings:
        print("AVERTISSEMENT:", w)

    ordered = sorted(entries, key=lambda e: e["u"])
    first_seen = {}
    for i, e in enumerate(ordered):
        first_seen.setdefault(e["new"], i)
    cumulative_errors = []
    for i, e in enumerate(ordered):
        text = "".join(e["mots"])
        for w, j in first_seen.items():
            if j > i and w != e["new"] and w in text:
                cumulative_errors.append(
                    f"U{e['u']}: utilise « {w} » (introduit en U{ordered[j]['u']}) avant son introduction — {e['rep']}"
                )
    if cumulative_errors:
        print("ERREURS CUMULATIVES (mot nouveau utilisé avant son introduction):")
        for x in cumulative_errors:
            print(" -", x)
        sys.exit(1)

    counts = {}
    for e in entries:
        counts[e["u"]] = counts.get(e["u"], 0) + 1
    bad = {u: c for u, c in counts.items() if c != 7}
    if bad:
        print("AVERTISSEMENT: unités sans exactement 7 phrases:", bad)

    model = genanki.Model(
        MODEL_ID,
        "Duolingo S6 — Remise en ordre (chinois)",
        fields=[{"name": f} for f in FIELDS],
        templates=[{"name": "Ordre des mots", "qfmt": QFMT, "afmt": AFMT}],
        css=CSS,
    )

    all_decks = []
    notes = []
    rng = random.Random(20240606)
    for u in sorted(names):
        deck_id = BASE_DECK_ID + u
        deck = genanki.Deck(deck_id, f"Chinois Duolingo S6 — Ordre des mots::U{u:02d} — {names[u]}")
        all_decks.append(deck)
        for e in [x for x in entries if x["u"] == u]:
            shuffled = e["mots"][:]
            rng.shuffle(shuffled)
            fields = [
                f"U{u:02d} — {names[u]}",
                e["fr"],
                " ".join(shuffled),
                e["rep"],
                " ; ".join(e["alt"]),
                e["new"],
                e["pin"],
                e["sens"],
                "",
            ]
            note = genanki.Note(
                model=model,
                fields=fields,
                guid=genanki.guid_for(f"s6-{u}-{e['fr']}"),
                tags=[f"S6", f"U{u:02d}"],
            )
            notes.append(note)
            deck.add_note(note)

    pkg = genanki.Package(all_decks)
    pkg.write_to_file(OUT)

    vocab_path = os.path.join(os.path.dirname(OUT), "vocabulaire_appris.md")
    with open(vocab_path, "w", encoding="utf-8") as f:
        f.write("# Vocabulaire appris (cumulatif)\n\n")
        f.write("Mots nouveaux introduits phrase par phrase, dans l'ordre du deck. ")
        f.write("À partir de chaque ligne, tout ce qui est au-dessus est considéré comme connu.\n\n")
        f.write(f"Total : {len(ordered)} mots nouveaux.\n\n")
        for u in sorted(names):
            f.write(f"## U{u:02d} — {names[u]}\n\n")
            f.write("| Mot | Pinyin | Sens |\n|---|---|---|\n")
            for e in [x for x in ordered if x["u"] == u]:
                f.write(f"| {e['new']} | {e['pin']} | {e['sens']} |\n")
            f.write("\n")
    print(f"OK: {len(notes)} notes, {len(all_decks)} paquets -> {OUT}")
    print(f"OK: vocabulaire cumulatif -> {vocab_path}")

if __name__ == "__main__":
    main()
