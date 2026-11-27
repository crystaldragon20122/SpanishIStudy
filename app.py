"""
¡Repaso! — Spanish I midterm study app (Units 1 & 2), Quizlet-style.

Run locally:   streamlit run app.py
Deploy:        push this folder to GitHub, then create an app on
               https://share.streamlit.io pointing at app.py
"""

import html
import json
import random
import re
import time

import streamlit as st
import streamlit.components.v1 as components

from engine import (
    ALL_TOPICS,
    balanced_sample,
    build_questions,
    check_typed,
    norm,
)
from quiz_data import COUNTRIES, GRAMMAR, PLACES_FOR_AL, VOCAB, number_to_spanish, time_to_spanish

st.set_page_config(page_title="¡Repaso! · Spanish I", page_icon="🇪🇸", layout="centered",
                   initial_sidebar_state="collapsed")

# ---------------------------------------------------------------------------
# Look & feel
# ---------------------------------------------------------------------------
BLUE, NAVY, BG, LINE = "#4255FF", "#2E3856", "#F6F7FB", "#D9DDE8"
GREEN, RED, YELLOW, GREY = "#18AE79", "#FF725B", "#FFCD1F", "#586380"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700;800&display=swap');
html, body, [class*="css"], .stApp, button, input, textarea {{ font-family: 'Figtree', sans-serif !important; }}
.stApp {{ background: {BG}; }}
#MainMenu, footer, header [data-testid="stToolbar"] {{ visibility: hidden; }}
.block-container {{ padding-top: 1.6rem; max-width: 820px; }}
h1, h2, h3, h4 {{ color: {NAVY}; font-weight: 800 !important; }}

/* ---------- generic buttons ---------- */
.stButton > button, .stFormSubmitButton > button {{
  border-radius: 10px; font-weight: 700; border: 2px solid {LINE}; color: {NAVY};
  background: white; transition: all .12s ease; padding: .55rem 1.1rem;
}}
.stButton > button:hover, .stFormSubmitButton > button:hover {{ border-color: {BLUE}; color: {BLUE}; }}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {{
  background: {BLUE}; border-color: {BLUE}; color: white;
}}
.stButton > button[kind="primary"]:hover {{ background: #3446e6; color: white; }}

/* ---------- top mode tiles ---------- */
[class*="st-key-nav-"] button {{
  height: 70px; background: white; border: none; border-bottom: 4px solid transparent;
  box-shadow: 0 2px 8px rgba(46,56,86,.08); font-size: .95rem; white-space: pre-line; line-height: 1.25;
}}
[class*="st-key-nav-"] button:hover {{ border-bottom-color: {LINE}; color: {NAVY}; }}
[class*="st-key-nav-on-"] button {{ border-bottom-color: {BLUE}; color: {BLUE}; }}

/* ---------- answer tiles (Learn / Test) ---------- */
[class*="st-key-opt-"] button {{
  min-height: 68px; justify-content: flex-start; text-align: left; font-weight: 600;
  font-size: 1.02rem; background: white; border: 2px solid {LINE}; border-radius: 12px;
}}
[class*="st-key-opt-"] button p {{ text-align: left; }}
[class*="st-key-opt-"] button:hover {{ border-color: {BLUE}; color: {NAVY}; background: #F0F2FF; }}

/* ---------- match tiles ---------- */
[class*="st-key-mt-"] button {{
  min-height: 105px; background: white; border: 2px solid {LINE}; border-radius: 12px;
  font-weight: 700; font-size: 1rem; box-shadow: 0 2px 6px rgba(46,56,86,.06);
}}
[class*="st-key-mt-sel-"] button {{ border-color: {BLUE}; background: #E8EBFF; color: {BLUE}; }}
[class*="st-key-mt-bad-"] button {{ border-color: {RED}; background: #FFEDE9; color: {RED}; }}

/* ---------- know / still learning ---------- */
.st-key-fc-no button {{ border-color: #FFC2B6; color: {RED}; height: 52px; }}
.st-key-fc-no button:hover {{ background: #FFF1EE; border-color: {RED}; color: {RED}; }}
.st-key-fc-yes button {{ border-color: #A7E6CF; color: {GREEN}; height: 52px; }}
.st-key-fc-yes button:hover {{ background: #E9FBF4; border-color: {GREEN}; color: {GREEN}; }}

/* ---------- inputs ---------- */
.stTextInput input {{ font-size: 1.2rem; padding: .8rem; border-radius: 10px; background: {BG}; }}
div[data-baseweb="select"] > div {{ border-radius: 10px; background: white; }}
div[data-testid="stForm"] {{ border: none; padding: 0; }}

/* ---------- custom HTML pieces ---------- */
.hero {{ background: white; border-radius: 18px; padding: 22px 26px; margin-bottom: 14px;
        box-shadow: 0 2px 10px rgba(46,56,86,.07); display:flex; justify-content:space-between; align-items:center; }}
.hero h1 {{ margin: 0; font-size: 1.9rem; padding: 0; }}
.hero .sub {{ color: {GREY}; font-weight: 600; margin-top: 2px; }}
.pill {{ display:inline-block; background: #E8EBFF; color: {BLUE}; padding: 3px 12px; border-radius: 99px;
        font-weight: 700; font-size: .8rem; margin-right: 6px; }}
.card {{ background: white; border-radius: 18px; padding: 30px 32px; margin: 10px 0 18px;
        box-shadow: 0 4px 16px rgba(46,56,86,.08); }}
.card .label {{ color: {GREY}; font-weight: 700; font-size: .78rem; letter-spacing: .06em; text-transform: uppercase; }}
.card .prompt {{ color: {NAVY}; font-size: 1.55rem; font-weight: 600; margin-top: 14px; line-height: 1.35; }}
.card .prompt strong {{ font-weight: 800; }}
.bar {{ display:flex; align-items:center; gap: 12px; margin: 4px 0 2px; }}
.bar .track {{ flex:1; height: 10px; background: {LINE}; border-radius: 99px; overflow:hidden; }}
.bar .fill {{ height: 100%; background: {BLUE}; border-radius: 99px; transition: width .3s; }}
.bar .num {{ color: {GREY}; font-weight: 700; font-size: .9rem; min-width: 64px; text-align:right; }}
.chip {{ display:inline-flex; align-items:center; gap:6px; font-weight:800; padding: 3px 12px; border-radius: 99px; font-size:.9rem; }}
.chip.ok {{ background:#E3F8F0; color:{GREEN}; }} .chip.no {{ background:#FFEDE9; color:{RED}; }}
.opt {{ border:2px solid {LINE}; border-radius:12px; padding: 18px 18px; margin-bottom: 12px; background:white;
       font-weight:600; font-size:1.02rem; color:{NAVY}; min-height: 68px; }}
.opt.right {{ border-color:{GREEN}; background:#E9FBF4; }} .opt.right::before {{ content:"✓  "; color:{GREEN}; font-weight:800; }}
.opt.wrong {{ border-color:{RED}; background:#FFF1EE; }}  .opt.wrong::before {{ content:"✕  "; color:{RED}; font-weight:800; }}
.opt.dim {{ opacity:.45; }}
.fb {{ border-radius: 12px; padding: 14px 18px; font-weight: 700; margin-bottom: 12px; }}
.fb.ok {{ background:#E3F8F0; color:#0d7a54; }} .fb.no {{ background:#FFEDE9; color:#c2412b; }} .fb.tip {{ background:#FFF7D6; color:#7a5d00; font-weight:600; }}
.terms {{ background:white; border-radius:16px; overflow:hidden; box-shadow: 0 2px 10px rgba(46,56,86,.06); margin-bottom: 18px; }}
.terms .row {{ display:flex; border-bottom: 1px solid #EDEFF4; }}
.terms .row:last-child {{ border-bottom:none; }}
.terms .t {{ flex: 0 0 42%; padding: 14px 20px; font-weight:700; color:{NAVY}; border-right: 2px solid #EDEFF4; }}
.terms .d {{ flex: 1; padding: 14px 20px; color:{NAVY}; }}
.terms .head {{ background:#F0F2FF; color:{BLUE}; font-weight:800; padding: 12px 20px; font-size:.95rem; }}
.ring {{ width:150px; height:150px; border-radius:50%; display:flex; align-items:center; justify-content:center; margin:auto; }}
.ring .inner {{ width:118px; height:118px; background:white; border-radius:50%; display:flex; flex-direction:column;
               align-items:center; justify-content:center; font-weight:800; font-size:2rem; color:{NAVY}; }}
.ring .inner small {{ font-size:.75rem; color:{GREY}; font-weight:700; }}
.center {{ text-align:center; }}
.muted {{ color:{GREY}; font-weight:600; }}
</style>
""", unsafe_allow_html=True)


def md_label(s: str) -> str:
    """Make text safe for a st.button label (labels render markdown)."""
    return re.sub(r"([_*`$#\[\]<>~|])", r"\\\1", s)


def rich(s: str) -> str:
    """Escape HTML, keep **bold** from prompts."""
    s = html.escape(s)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)


def plain(s: str) -> str:
    return s.replace("**", "")


def html_block(s: str):
    st.markdown(s, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Study sets (Quizlet-style)
# ---------------------------------------------------------------------------
SETS = {
    "⭐ Full midterm review — Units 1 & 2": list(ALL_TOPICS),
    "Unit 1 · Getting to know you (all)": [k for k, v in ALL_TOPICS.items() if v[2] == "Unit 1"],
    "Unit 2 · Friends & Family (all)": [k for k, v in ALL_TOPICS.items() if v[2] == "Unit 2"],
}
for k, v in ALL_TOPICS.items():
    SETS[f"{v[2]} · {k}"] = [k]

MODES = [
    ("cards", "🃏", "Flashcards"),
    ("learn", "🧠", "Learn"),
    ("write", "✍️", "Write"),
    ("test", "📝", "Test"),
    ("match", "🧩", "Match"),
    ("terms", "📖", "Terms"),
]

ss = st.session_state
ss.setdefault("mode", "cards")
ss.setdefault("sig", None)
ss.setdefault("best_match", {})


def count_terms(topic_keys):
    n = 0
    for k in topic_keys:
        kind, name, _ = ALL_TOPICS[k]
        if kind == "vocab":
            n += len(VOCAB[name]["items"])
        elif kind == "grammar":
            n += len(GRAMMAR[name]["items"]) or (len(PLACES_FOR_AL) if "al vs" in name else len(COUNTRIES))
        else:
            n += 25 if "Numbers" in name else 15
    return n


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
set_name = st.selectbox("Study set", list(SETS), key="set_name", label_visibility="collapsed")
topics = SETS[set_name]
title = set_name.split("·", 1)[-1].strip() if "·" in set_name else set_name.replace("⭐ ", "")
html_block(f"""
<div class="hero">
  <div>
    <div class="sub">Spanish I · FL112 · Midterm review</div>
    <h1>{html.escape(title)}</h1>
    <div style="margin-top:8px"><span class="pill">{count_terms(topics)} terms</span><span class="pill">{len(topics)} topic{'s' if len(topics) != 1 else ''}</span></div>
  </div>
  <div style="font-size:3rem">🇪🇸</div>
</div>""")

cols = st.columns(len(MODES))
for col, (key, icon, label) in zip(cols, MODES):
    with col:
        state = "on" if ss.mode == key else "off"
        with st.container(key=f"nav-{state}-{key}"):
            if st.button(f"{icon}\n{label}", key=f"navbtn-{key}", use_container_width=True):
                ss.mode = key
                st.rerun()

with st.expander("⚙️ Options"):
    o1, o2 = st.columns(2)
    direction = o1.radio("Answer with", ["Spanish", "English", "Both (mixed)"], key="direction", horizontal=False,
                         help="Spanish: you see the English and answer in Spanish.")
    n_q = o2.slider("Questions per round (Learn / Write / Test)", 5, 60, 20, 5, key="n_q")
    shuffle = o2.toggle("Shuffle flashcards", value=True, key="shuffle")
DIR = {"Spanish": "EN → ES", "English": "ES → EN", "Both (mixed)": "Mixed"}[direction]

# ---------------------------------------------------------------------------
# Round setup — rebuild automatically when set / mode / options change
# ---------------------------------------------------------------------------
def new_round():
    mode = ss.mode
    if mode in ("learn", "write", "test"):
        pool = build_questions(topics, "Mixed" if mode == "test" else DIR)
        qs = balanced_sample(pool, min(n_q if mode != "test" else max(n_q, 30), len(pool)))
        for item in qs:
            if mode == "learn":
                item["typed"] = False
            elif mode == "write":
                item["typed"] = not item["mc_only"]
            else:  # test: about a third written
                item["typed"] = (not item["mc_only"]) and random.random() < 0.35
        ss.quiz, ss.i, ss.right, ss.wrong = qs, 0, 0, 0
        ss.answered, ss.result, ss.missed = False, None, []
    elif mode == "cards":
        cards = build_questions(topics, DIR)
        if not shuffle:
            cards.sort(key=lambda c: (c["topic"], c.get("front") or c["prompt"]))
        ss.deck, ss.known, ss.learning, ss.fc_total = cards, 0, 0, len(cards)
        ss.fc_round_missed = []
    elif mode == "match":
        pool = [c for c in build_questions(topics, "ES → EN")
                if c.get("front") and len(c["front"]) <= 38 and len(c["answer"]) <= 38]
        seen, pairs = set(), []
        for c in pool:
            if norm(c["front"], False) not in seen and norm(c["answer"], False) not in seen:
                pairs.append((c["front"], c["answer"]))
                seen |= {norm(c["front"], False), norm(c["answer"], False)}
            if len(pairs) == 6:
                break
        tiles = [{"text": t, "pair": i, "done": False} for i, p in enumerate(pairs) for t in p]
        random.shuffle(tiles)
        ss.m_tiles, ss.m_sel, ss.m_bad = tiles, None, set()
        ss.m_start, ss.m_end, ss.m_penalty = time.time(), None, 0.0


sig = (ss.mode, set_name, DIR, n_q, shuffle)
if ss.sig != sig:
    ss.sig = sig
    new_round()


def progress_bar(done, total, extra=""):
    pct = 0 if not total else 100 * done / total
    html_block(f"""<div class="bar"><div class="track"><div class="fill" style="width:{pct:.1f}%"></div></div>
    <div class="num">{done} / {total}</div></div>{extra}""")


# ---------------------------------------------------------------------------
# Learn / Write / Test
# ---------------------------------------------------------------------------
def grade(item, ok, msg="", user="", close=False):
    ss.answered, ss.result = True, (ok, msg, close, user)
    if ok:
        ss.right += 1
    else:
        ss.wrong += 1
        ss.missed.append({**item, "your": user})


def next_q():
    ss.i += 1
    ss.answered, ss.result = False, None


def render_quiz():
    total = len(ss.quiz)
    if not total:
        st.info("No questions in this set.")
        return
    if ss.i >= total:
        render_results()
        return
    item = ss.quiz[ss.i]
    progress_bar(ss.i, total, f"""<div style="margin:6px 0 0"><span class="chip ok">✓ {ss.right}</span>
        <span class="chip no">✕ {ss.wrong}</span></div>""")
    typed = item.get("typed", False)
    label = html.escape(item["topic"]) + (" · Write" if typed else " · Choose")
    html_block(f'<div class="card"><div class="label">{label}</div><div class="prompt">{rich(item["prompt"])}</div></div>')

    if not ss.answered:
        if typed:
            with st.form(key=f"form{ss.i}", border=False):
                ans = st.text_input("Type the answer", key=f"t{ss.i}", placeholder="Type the answer (accents optional)",
                                    label_visibility="collapsed")
                c1, c2 = st.columns([1, 1])
                go = c1.form_submit_button("Answer", type="primary", use_container_width=True)
                idk = c2.form_submit_button("Don't know?", use_container_width=True)
            st.caption("Accents to copy: á é í ó ú ñ ü ¿ ¡")
            if go or idk:
                status, msg = check_typed("" if idk else ans, item["accept"])
                grade(item, status == "correct", msg, user="" if idk else ans, close=(status == "close"))
                st.rerun()
        else:
            c = st.columns(2)
            for n, opt in enumerate(item["choices"]):
                with c[n % 2]:
                    with st.container(key=f"opt-{ss.i}-{n}"):
                        if st.button(md_label(opt), key=f"ob-{ss.i}-{n}", use_container_width=True):
                            grade(item, opt == item["answer"], user=opt)
                            st.rerun()
    else:
        ok, msg, close, user = ss.result
        if not typed:
            c = st.columns(2)
            for n, opt in enumerate(item["choices"]):
                cls = "right" if opt == item["answer"] else ("wrong" if opt == user else "dim")
                c[n % 2].markdown(f'<div class="opt {cls}">{html.escape(opt)}</div>', unsafe_allow_html=True)
        if ok:
            html_block(f'<div class="fb ok">{random.choice(["¡Perfecto!", "¡Muy bien!", "¡Excelente!", "Nice work!", "¡Correcto!"])} 🎉</div>')
            if msg:
                html_block(f'<div class="fb tip">{rich(msg.replace("✔️ ", ""))}</div>')
        else:
            if typed:
                head = "So close — check your spelling." if close else ("No worries, you're learning!" if not user else "Not quite.")
                you = f"<br><span style='font-weight:600'>You wrote: <s>{html.escape(user)}</s></span>" if user else ""
                html_block(f'<div class="fb no">{head}{you}<br><span style="font-weight:600">Correct answer:</span> {html.escape(item["answer"])}</div>')
            else:
                html_block('<div class="fb no">Not quite — study the right answer above.</div>')
        if item["explain"]:
            html_block(f'<div class="fb tip">💡 {rich(item["explain"])}</div>')
        st.button("Continue →", type="primary", on_click=next_q, use_container_width=True)


def render_results():
    total = len(ss.quiz)
    pct = round(100 * ss.right / total) if total else 0
    color = GREEN if pct >= 80 else (YELLOW if pct >= 60 else RED)
    msg = ("You're ready for the midterm! 🌟" if pct >= 90 else
           "Great job — review the misses and go again." if pct >= 70 else
           "Keep going! Try Flashcards on the topics below, then retry.")
    if pct >= 90:
        st.balloons()
    html_block(f"""
    <div class="card center">
      <h2 style="margin-top:0">{msg}</h2>
      <div class="ring" style="background:conic-gradient({color} {pct * 3.6}deg, {LINE} 0)">
        <div class="inner">{pct}%<small>SCORE</small></div></div>
      <div style="margin-top:14px"><span class="chip ok">✓ Correct {ss.right}</span>&nbsp;
      <span class="chip no">✕ Incorrect {ss.wrong}</span></div>
    </div>""")
    c1, c2 = st.columns(2)
    if ss.missed and c1.button("🔁 Retry the missed terms", type="primary", use_container_width=True):
        retry = []
        for m in ss.missed:
            r = {k: v for k, v in m.items() if k != "your"}
            if r["choices"]:
                r["choices"] = random.sample(r["choices"], len(r["choices"]))
            retry.append(r)
        random.shuffle(retry)
        ss.quiz, ss.i, ss.right, ss.wrong = retry, 0, 0, 0
        ss.answered, ss.result, ss.missed = False, None, []
        st.rerun()
    if (c2 if ss.missed else c1).button("🆕 New round", use_container_width=True):
        new_round()
        st.rerun()
    if ss.missed:
        rows = "".join(f'<div class="row"><div class="t">{rich(m["prompt"])}</div><div class="d">{html.escape(m["answer"])}'
                       + (f'<br><small class="muted">You: {html.escape(m["your"])}</small>' if m["your"] else "")
                       + "</div></div>" for m in ss.missed)
        html_block(f'<h4>Terms to study ({len(ss.missed)})</h4><div class="terms">{rows}</div>')


# ---------------------------------------------------------------------------
# Flashcards (click the card to flip it)
# ---------------------------------------------------------------------------
def flip_card(front, back, topic, uid):
    data = json.dumps({"f": front, "b": back, "t": topic})
    components.html(f"""
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@600;700&display=swap" rel="stylesheet">
<style>
 body {{ margin:0; font-family:'Figtree',sans-serif; background:transparent; }}
 .scene {{ perspective: 1400px; width:100%; height:330px; cursor:pointer; }}
 .flip {{ position:relative; width:100%; height:100%; transition: transform .5s cubic-bezier(.4,.2,.2,1); transform-style: preserve-3d; }}
 .flip.on {{ transform: rotateX(180deg); }}
 .face {{ position:absolute; inset:6px; backface-visibility:hidden; background:white; border-radius:18px;
         box-shadow: 0 6px 22px rgba(46,56,86,.12); display:flex; align-items:center; justify-content:center;
         text-align:center; padding: 30px; box-sizing:border-box; color:{NAVY}; font-size: 2rem; font-weight:700; line-height:1.3; }}
 .back {{ transform: rotateX(180deg); color:{BLUE}; }}
 .tag {{ position:absolute; top:16px; left:22px; font-size:.75rem; letter-spacing:.06em; color:{GREY}; text-transform:uppercase; font-weight:700; }}
 .hint {{ position:absolute; bottom:14px; width:100%; left:0; text-align:center; font-size:.8rem; color:#939bb4; font-weight:600; }}
</style>
<div class="scene" onclick="document.getElementById('c').classList.toggle('on')">
 <div class="flip" id="c">
  <div class="face"><span class="tag" id="t1"></span><span id="f"></span><span class="hint">Click card to flip 👆</span></div>
  <div class="face back"><span class="tag">Answer</span><span id="b"></span></div>
 </div>
</div>
<script>
 const d = {data};
 document.getElementById('f').textContent = d.f;
 document.getElementById('b').textContent = d.b;
 document.getElementById('t1').textContent = d.t;
 if (d.f.length > 60) document.querySelectorAll('.face').forEach(e => e.style.fontSize='1.4rem');
 document.addEventListener('keydown', e => {{ if (e.code==='Space') {{ e.preventDefault(); document.getElementById('c').classList.toggle('on'); }} }});
 // uid {uid}
</script>""", height=345)


def fc_answer(knew):
    card = ss.deck.pop(0)
    if knew:
        ss.known += 1
    else:
        ss.learning += 1
        ss.fc_round_missed.append(card)


def render_flashcards():
    done = ss.known + ss.learning
    if not ss.deck:
        if ss.fc_round_missed:
            html_block(f"""<div class="card center"><h2 style="margin-top:0">Round complete! 🙌</h2>
            <p class="muted">You know <b style="color:{GREEN}">{ss.known}</b> and are still learning
            <b style="color:{RED}">{ss.learning}</b>.</p></div>""")
            c1, c2 = st.columns(2)
            if c1.button(f"Keep reviewing {len(ss.fc_round_missed)} terms", type="primary", use_container_width=True):
                ss.deck = random.sample(ss.fc_round_missed, len(ss.fc_round_missed))
                ss.fc_total, ss.known, ss.learning, ss.fc_round_missed = len(ss.deck), 0, 0, []
                st.rerun()
            if c2.button("Restart all cards", use_container_width=True):
                new_round()
                st.rerun()
        else:
            st.balloons()
            html_block('<div class="card center"><h2 style="margin-top:0">You know every card in this set! 🌟</h2>'
                       '<p class="muted">Try <b>Learn</b> or <b>Test</b> next.</p></div>')
            if st.button("Restart cards", type="primary"):
                new_round()
                st.rerun()
        return
    progress_bar(done, ss.fc_total, f"""<div style="margin:6px 0 0"><span class="chip no">Still learning {ss.learning}</span>
        <span class="chip ok">Know {ss.known}</span></div>""")
    card = ss.deck[0]
    front = card.get("front") or plain(card["prompt"])
    back = card.get("back") or card["answer"]
    if not card.get("front") and card["explain"]:
        back = f"{back}\n\n{card['explain']}"
    flip_card(front, back.replace("  \n", " "), card["topic"], f"{ss.fc_total}-{done}")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(key="fc-no"):
            st.button("✕  Still learning", on_click=fc_answer, args=(False,), use_container_width=True)
    with c2:
        with st.container(key="fc-yes"):
            st.button("✓  Know", on_click=fc_answer, args=(True,), use_container_width=True)


# ---------------------------------------------------------------------------
# Match game
# ---------------------------------------------------------------------------
def match_click(idx):
    tiles = ss.m_tiles
    ss.m_bad = set()
    if ss.m_sel is None:
        ss.m_sel = idx
        return
    if ss.m_sel == idx:
        ss.m_sel = None
        return
    a, b = tiles[ss.m_sel], tiles[idx]
    if a["pair"] == b["pair"]:
        a["done"] = b["done"] = True
        if all(t["done"] for t in tiles):
            ss.m_end = time.time()
    else:
        ss.m_bad = {ss.m_sel, idx}
        ss.m_penalty += 1.0
    ss.m_sel = None


def render_match():
    if not ss.m_tiles:
        st.info("Match works with vocabulary sets — pick a 📘 topic or a unit.")
        return
    if ss.m_end:
        t = ss.m_end - ss.m_start + ss.m_penalty
        best = ss.best_match.get(set_name)
        if best is None or t < best:
            ss.best_match[set_name] = best = t
        html_block(f"""<div class="card center"><h2 style="margin-top:0">¡Fantástico! 🧩</h2>
        <div style="font-size:3rem;font-weight:800;color:{BLUE}">{t:.1f}s</div>
        <p class="muted">Includes {ss.m_penalty:.0f}s of penalties · Your best: {best:.1f}s</p></div>""")
        if st.button("Play again", type="primary", use_container_width=True):
            new_round()
            st.rerun()
        return
    components.html(f"""
    <div style="font-family:'Figtree',sans-serif;display:flex;justify-content:space-between;color:{NAVY};font-weight:700;font-size:1.1rem">
      <span>Match each Spanish term with its meaning</span>
      <span>⏱ <span id="t">0.0</span>s <span style="color:{RED};font-size:.9rem">{f'+{ss.m_penalty:.0f}s' if ss.m_penalty else ''}</span></span>
    </div>
    <script>const s={ss.m_start * 1000};setInterval(()=>document.getElementById('t').textContent=((Date.now()-s)/1000).toFixed(1),100);</script>
    """, height=34)
    cols = st.columns(4)
    for i, tile in enumerate(ss.m_tiles):
        with cols[i % 4]:
            if tile["done"]:
                st.markdown("<div style='min-height:105px;margin-bottom:16px'></div>", unsafe_allow_html=True)
                continue
            state = "sel" if ss.m_sel == i else ("bad" if i in ss.m_bad else "off")
            with st.container(key=f"mt-{state}-{i}"):
                st.button(md_label(tile["text"]), key=f"mtb-{i}", on_click=match_click, args=(i,), use_container_width=True)
    st.button("↻ New tiles", on_click=new_round)


# ---------------------------------------------------------------------------
# Terms list
# ---------------------------------------------------------------------------
def topic_rows(key):
    kind, name, _ = ALL_TOPICS[key]
    if kind == "vocab":
        return VOCAB[name]["items"]
    if kind == "grammar" and GRAMMAR[name]["items"]:
        return [(p, f"{a} — {e}") for p, a, _, e in GRAMMAR[name]["items"]]
    if name.startswith("al vs"):
        return [(f"{art} {p}", f"ir {'al' if art == 'el' else 'a la'} {p}") for art, p in PLACES_FOR_AL]
    if name.startswith("Countries"):
        return [(c, f"{cap} · {nat}") for c, cap, nat in COUNTRIES]
    if name.startswith("Numbers"):
        return [(str(n), number_to_spanish(n)) for n in list(range(0, 31)) + list(range(40, 101, 10))]
    return [(f"{h}:{m:02d}", time_to_spanish(h, m)) for h, m in [(1, 0), (1, 15), (2, 30), (3, 40), (7, 45), (12, 0), (12, 5)]]


def render_terms():
    search = st.text_input("Search", placeholder="🔎  Search terms in Spanish or English", label_visibility="collapsed")
    s = norm(search, False) if search else ""
    shown = 0
    for key in topics:
        rows = topic_rows(key)
        if s:
            rows = [r for r in rows if s in norm(r[0], False) or s in norm(r[1], False)]
        if not rows:
            continue
        shown += len(rows)
        body = "".join(f'<div class="row"><div class="t">{rich(a)}</div><div class="d">{rich(b)}</div></div>' for a, b in rows)
        html_block(f'<div class="terms"><div class="head">{html.escape(key)} · {len(rows)}</div>{body}</div>')
    if not shown:
        st.info("No terms match your search.")


# ---------------------------------------------------------------------------
# Route
# ---------------------------------------------------------------------------
if ss.mode == "cards":
    render_flashcards()
elif ss.mode in ("learn", "write", "test"):
    render_quiz()
elif ss.mode == "match":
    render_match()
else:
    render_terms()

html_block(f'<p class="center muted" style="margin-top:30px;font-size:.85rem">¡Buena suerte en el examen! 🍀</p>')
