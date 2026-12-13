# -*- coding: utf-8 -*-
"""
동화중 2학년 2학기 2차 예상문제 (2회) 웹 시험지 생성기
- 국어 20문항(만점 100), 수학 20문항(만점 100) + 나머지 5과목(도덕·과학·영어·생활중국어·역사)
  → 7과목 140문항, 과목별 만점 100점
- 수학 도형은 실제 수학 좌표로 계산해 인라인 SVG로 그린다(표시한 길이·비율이 픽셀과 일치)
- 나머지 5과목 문항은 work/dh2-2-rest/*.json 에서 읽어 온다(그 폴더의 JSON이 원본).
- CSS/동작(JS)은 dh2-quiz-site/gaun1-2/index.html 구조를 그대로 쓰고 값만 바꾼다.
"""
import datetime
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "gaun1-2", "index.html")
REST = os.path.join(HERE, "..", "..", "work", "dh2-2-rest")
# 탭·문항은 시험 일정 순: 도덕(12/15) · 과학(12/15) · 영어(12/15) · 생활중국어(12/16) · 역사(12/16)
REST_FILES = ["moral.json", "science.json", "english.json", "chinese.json", "history.json"]

# ─────────────────────────── SVG 도형 도구 ───────────────────────────


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _mul(a, k):
    return (a[0] * k, a[1] * k)


def _len(a):
    return math.hypot(a[0], a[1])


def _unit(a):
    L = _len(a)
    return (a[0] / L, a[1] / L)


def poly(pts, fill="#eef6f2", stroke="#17795e", w=1.6, dash=None):
    return {"t": "poly", "pts": pts, "fill": fill, "stroke": stroke, "w": w, "dash": dash}


def line(p, q, stroke="#17795e", w=1.6, dash=None):
    return {"t": "line", "p": p, "q": q, "stroke": stroke, "w": w, "dash": dash}


def dot(p):
    return {"t": "dot", "p": p}


def label(p, text, dx=0, dy=0, anchor="middle", size=12.5):
    return {"t": "label", "p": p, "text": text, "dx": dx, "dy": dy, "anchor": anchor, "size": size}


def free(p, text, dx=0, dy=0, anchor="middle", size=11):
    return {"t": "text", "p": p, "text": text, "dx": dx, "dy": dy, "anchor": anchor, "size": size}


def right(v, a, b, r=9):
    return {"t": "right", "v": v, "a": a, "b": b, "r": r}


def para(p, q, n=2):
    return {"t": "para", "p": p, "q": q, "n": n}


def dim(p, q, text, off=(0, 24)):
    return {"t": "dim", "p": p, "q": q, "text": text, "off": off}


def render_fig(shapes, s, pad=9):
    # 도형 좌표 + 글자·치수선이 실제로 차지하는 자리까지 모두 모아 viewBox를 잡는다(잘림 방지).
    pts = []
    for sh in shapes:
        pts += sh.get("pts", [])
        for key in ("p", "q", "v"):
            if key in sh:
                pts.append(sh[key])
        if sh["t"] in ("label", "text"):
            pts.append((sh["p"][0] + sh["dx"] / s, sh["p"][1] - sh["dy"] / s))
        elif sh["t"] == "dim":
            off = sh["off"]
            ou = _unit(off)
            for base in (sh["p"], sh["q"]):
                e = (base[0] + off[0] / s, base[1] - off[1] / s)
                pts.append(e)
                pts.append((e[0] + ou[0] * 16 / s, e[1] - ou[1] * 16 / s))
    minx = min(p[0] for p in pts)
    maxx = max(p[0] for p in pts)
    miny = min(p[1] for p in pts)
    maxy = max(p[1] for p in pts)
    W = (maxx - minx) * s + 2 * pad
    H = (maxy - miny) * s + 2 * pad

    def T(p):
        return (pad + (p[0] - minx) * s, pad + (maxy - p[1]) * s)

    def f(n):
        return ("%.1f" % n)

    out = []
    for sh in shapes:
        t = sh["t"]
        if t == "poly":
            d = " ".join("%s,%s" % (f(T(p)[0]), f(T(p)[1])) for p in sh["pts"])
            out.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (
                d, sh["fill"], sh["stroke"], sh["w"],
                ' stroke-dasharray="%s"' % sh["dash"] if sh["dash"] else ""))
        elif t == "line":
            p, q = T(sh["p"]), T(sh["q"])
            dash = ' stroke-dasharray="%s"' % sh["dash"] if sh["dash"] else ""
            out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>' % (
                f(p[0]), f(p[1]), f(q[0]), f(q[1]), sh["stroke"], sh["w"], dash))
        elif t == "dot":
            p = T(sh["p"])
            out.append('<circle cx="%s" cy="%s" r="2.6" fill="#17795e"/>' % (f(p[0]), f(p[1])))
        elif t == "label":
            p = T(sh["p"])
            out.append('<text x="%s" y="%s" class="fl" font-size="%s" text-anchor="%s">%s</text>' % (
                f(p[0] + sh["dx"]), f(p[1] + sh["dy"]), sh["size"], sh["anchor"], sh["text"]))
        elif t == "text":
            p = T(sh["p"])
            out.append('<text x="%s" y="%s" class="dm" font-size="%s" text-anchor="%s">%s</text>' % (
                f(p[0] + sh["dx"]), f(p[1] + sh["dy"]), sh["size"], sh["anchor"], sh["text"]))
        elif t == "right":
            v, a, b = T(sh["v"]), T(sh["a"]), T(sh["b"])
            r = sh["r"]
            u1, u2 = _unit(_sub(a, v)), _unit(_sub(b, v))
            p1 = _add(v, _mul(u1, r))
            p3 = _add(v, _mul(u2, r))
            p2 = _add(p1, _mul(u2, r))
            out.append('<path d="M%s,%s L%s,%s L%s,%s" fill="none" stroke="#17795e" stroke-width="1.2"/>' % (
                f(p1[0]), f(p1[1]), f(p2[0]), f(p2[1]), f(p3[0]), f(p3[1])))
        elif t == "para":
            p, q = T(sh["p"]), T(sh["q"])
            u = _unit(_sub(q, p))
            n = (-u[1], u[0])
            base = _add(p, _mul(_sub(q, p), 0.5))
            for i in range(sh["n"]):
                c = _add(base, _mul(u, (i - (sh["n"] - 1) / 2.0) * 8))
                a1 = _add(_add(c, _mul(n, 4)), _mul(u, -6))
                a3 = _add(_add(c, _mul(n, -4)), _mul(u, -6))
                out.append('<path d="M%s,%s L%s,%s L%s,%s" fill="none" stroke="#17795e" stroke-width="1.3"/>' % (
                    f(a1[0]), f(a1[1]), f(c[0]), f(c[1]), f(a3[0]), f(a3[1])))
        elif t == "dim":
            P, Q = T(sh["p"]), T(sh["q"])
            off = sh["off"]
            P1, Q1 = _add(P, off), _add(Q, off)
            u = _unit(_sub(Q1, P1))
            n = (-u[1], u[0])
            out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9db3aa" stroke-width="1"/>' % (
                f(P1[0]), f(P1[1]), f(Q1[0]), f(Q1[1])))
            for E in (P1, Q1):
                a1 = _add(E, _add(_mul(u, 4), _mul(n, 4)))
                a2 = _add(E, _add(_mul(u, -4), _mul(n, -4)))
                out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#9db3aa" stroke-width="1"/>' % (
                    f(a1[0]), f(a1[1]), f(a2[0]), f(a2[1])))
            nu = _unit(off)
            mid = _mul(_add(P1, Q1), 0.5)
            tp = _add(_add(mid, _mul(nu, 12)), (0, 3))
            out.append('<text x="%s" y="%s" class="dm" text-anchor="middle">%s</text>' % (
                f(tp[0]), f(tp[1]), sh["text"]))
    return ('<svg viewBox="0 0 %s %s" width="%s" height="%s" class="fig" role="img" '
            'aria-label="조건에 맞게 그린 도형">\n%s\n</svg>' % (
                f(W), f(H), f(W), f(H), "\n".join(out)))


def figbox(svg, cap="※ 조건대로 실제 길이·비율에 맞게 그린 그림"):
    return '<figure class="figbox">%s<figcaption>%s</figcaption></figure>' % (svg, cap)


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


# ─────────────────────── 수학 도형 (좌표 검증 포함) ───────────────────────


def fig_m3():
    """직각삼각형 ABC(∠A=90°)에서 빗변 BC에 내린 수선 AH. BH=4, HC=9, AH=6."""
    B, H, C, A = (0, 0), (4, 0), (13, 0), (4, 6)
    assert close(_len(_sub(A, H)), 6) and close(_len(_sub(H, B)), 4) and close(_len(_sub(C, H)), 9)
    assert close(_sub(B, A)[0] * _sub(C, A)[0] + _sub(B, A)[1] * _sub(C, A)[1], 0)  # ∠A=90
    assert close(_sub(A, H)[0] * _sub(C, H)[0] + _sub(A, H)[1] * _sub(C, H)[1], 0)  # ∠H=90
    sh = [poly([A, B, C]), line(A, H), right(H, A, B),
          dot(A), dot(B), dot(C), dot(H),
          label(A, "A", 0, -13), label(B, "B", -12, 9, "end"), label(C, "C", 12, 9, "start"),
          label(H, "H", 8, -8, "start"),
          dim(B, H, "4 cm"), dim(H, C, "9 cm")]
    return render_fig(sh, 18)


def fig_m4():
    """직각삼각형 ABC, 빗변 BC에 수선 AH. BH=9, HC=16 → AB=15, AC=20, AH=12."""
    B, H, C = (0, 0), (9, 0), (25, 0)
    A = (9, 12)
    assert close(_len(_sub(A, B)), 15) and close(_len(_sub(A, C)), 20) and close(_len(_sub(A, H)), 12)
    assert close(_sub(B, A)[0] * _sub(C, A)[0] + _sub(B, A)[1] * _sub(C, A)[1], 0)
    sh = [poly([A, B, C]), line(A, H), right(H, A, B),
          dot(A), dot(B), dot(C), dot(H),
          label(A, "A", 0, -13), label(B, "B", -12, 9, "end"), label(C, "C", 12, 9, "start"),
          label(H, "H", 8, -8, "start"),
          dim(B, H, "9 cm"), dim(H, C, "16 cm")]
    return render_fig(sh, 10.5)


def fig_m5():
    """△ABC, DE∥BC, AD:DB=3:2, DE=6cm → BC=10cm."""
    B, C = (0, 0), (10, 0)
    A = (4.2, 7)
    D = _add(A, _mul(_sub(B, A), 0.6))
    E = _add(A, _mul(_sub(C, A), 0.6))
    assert close(_len(_sub(D, E)), 6)
    cr = _sub(E, D)[0] * _sub(C, B)[1] - _sub(E, D)[1] * _sub(C, B)[0]
    assert close(cr, 0)                      # DE∥BC (외적 0)
    assert close(_len(_sub(D, A)) / _len(_sub(B, D)), 3 / 2)
    sh = [poly([A, B, C]), line(D, E), para(D, E), para(B, C),
          dot(A), dot(B), dot(C), dot(D), dot(E),
          label(A, "A", 0, -12), label(B, "B", -11, 10, "end"), label(C, "C", 11, 10, "start"),
          label(D, "D", -11, 0, "end"), label(E, "E", 11, 0, "start"),
          dim(D, E, "6 cm", (0, -20)),
          free((5, 0), "AD : DB = 3 : 2", 0, 42)]
    return render_fig(sh, 24)


def fig_m6():
    """l∥m∥n. 한 횡단선 위 4cm·6cm, 다른 횡단선 위 6cm·x cm → x=9 (실제 길이와 같은 축척)."""
    s1, c1 = 0.8, 0.6                 # 첫째 횡단선의 방향 (sin, cos)
    h1 = 4 * s1                       # l과 m 사이의 수직 간격
    s2 = h1 / 6.0                     # 둘째 횡단선: 6cm가 같은 수직 간격을 지나도록
    c2 = math.sqrt(1 - s2 * s2)
    P1 = (2.0, 0.0)
    P2 = (P1[0] + 4 * c1, P1[1] + 4 * s1)
    P3 = (P1[0] + 10 * c1, P1[1] + 10 * s1)
    Q1 = (8.6, 0.0)
    Q2 = (Q1[0] + 6 * c2, Q1[1] + 6 * s2)
    Q3 = (Q1[0] + 15 * c2, Q1[1] + 15 * s2)
    assert close(_len(_sub(P1, P2)), 4) and close(_len(_sub(P2, P3)), 6)
    assert close(_len(_sub(Q1, Q2)), 6) and close(_len(_sub(Q2, Q3)), 9)
    assert close(P2[1], Q2[1]) and close(P3[1], Q3[1])   # l, m, n 이 서로 평행
    top = P3[1]
    xr = Q3[0] + 2.0
    sh = [line((0.6, top), (xr, top)), line((0.6, P2[1]), (xr, P2[1])),
          line((0.6, 0), (xr, 0)),
          line(P1, P3), line(Q1, Q3),
          dot(P1), dot(P2), dot(P3), dot(Q1), dot(Q2), dot(Q3),
          free((Q3[0] + 0.85, top + 0.45), "l", 0, 0, "start", 12),
          free((Q3[0] + 0.85, P2[1] + 0.45), "m", 0, 0, "start", 12),
          free((Q3[0] + 0.85, 0.45), "n", 0, 0, "start", 12),
          free(_mul(_add(P1, P2), 0.5), "4 cm", -13, 4, "end"),
          free(_mul(_add(P2, P3), 0.5), "6 cm", -13, 4, "end"),
          free(_mul(_add(Q1, Q2), 0.5), "6 cm", 13, 4, "start"),
          free(_mul(_add(Q2, Q3), 0.5), "x cm", 13, 4, "start")]
    return render_fig(sh, 12, pad=14)


def fig_m7():
    """△ABC의 두 중선 AD, BE의 교점 G. BG=8cm → BE=12cm (무게중심 2:1)."""
    B, C = (0, 0), (10, 0)
    A = (3, 7)
    D = _mul(_add(B, C), 0.5)
    E = _mul(_add(A, C), 0.5)
    G = _mul(_add(_add(A, B), C), 1 / 3.0)
    assert close(_len(_sub(B, G)) / _len(_sub(G, E)), 2)      # BG:GE = 2:1
    assert close(_len(_sub(A, G)) / _len(_sub(G, D)), 2)
    sh = [poly([A, B, C]), line(A, D), line(B, E),
          dot(A), dot(B), dot(C), dot(D), dot(E), dot(G),
          label(A, "A", 0, -12), label(B, "B", -11, 10, "end"), label(C, "C", 11, 10, "start"),
          label(D, "D", 0, 18), label(E, "E", 11, -6, "start"), label(G, "G", 8, 14, "start"),
          free(_mul(_add(B, G), 0.5), "8 cm", 4, 17)]
    return render_fig(sh, 24)


def fig_m8():
    """무게중심 G. △ABC=72cm² → △GBC=24cm² (넓이 6등분, △GBC=1/8? 아님 1/3)."""
    B, C = (0, 0), (12, 0)
    A = (4, 8)
    D = _mul(_add(B, C), 0.5)
    E = _mul(_add(A, C), 0.5)
    F = _mul(_add(A, B), 0.5)
    G = _mul(_add(_add(A, B), C), 1 / 3.0)

    def area(P, Q, R):
        return abs(_sub(Q, P)[0] * _sub(R, P)[1] - _sub(Q, P)[1] * _sub(R, P)[0]) / 2.0

    assert close(area(A, B, C), 48) and close(area(G, B, C) / area(A, B, C), 1 / 3.0)
    sh = [poly([A, B, C]), poly([G, B, C], fill="#d8ece2", stroke="#17795e", w=1.2),
          line(A, D), line(B, E), line(C, F),
          dot(A), dot(B), dot(C), dot(D), dot(E), dot(F), dot(G),
          label(A, "A", 0, -12), label(B, "B", -11, 10, "end"), label(C, "C", 11, 10, "start"),
          label(D, "D", 0, 18), label(E, "E", 12, -2, "start"), label(F, "F", -12, -2, "end"),
          label(G, "G", 6, 15, "start"),
          free((6.0, 0.0), "△ABC = 72 cm²", 0, 44, "middle", 11)]
    return render_fig(sh, 22)


def fig_m13():
    """좌표평면 위 두 점 A(-3,1), B(1,4). 두 점 사이의 거리 = 5."""
    A, B = (-3, 1), (1, 4)
    P = (1, 1)                                # 직각삼각형의 나머지 꼭짓점
    assert close(_len(_sub(B, A)), 5) and close(_len(_sub(P, A)), 4) and close(_len(_sub(B, P)), 3)
    assert close(_sub(P, A)[0] * _sub(B, P)[0] + _sub(P, A)[1] * _sub(B, P)[1], 0)
    sh = [line((-5, 0), (4.6, 0), "#8a8a8a", 1.2), line((0, -1.2), (0, 5.2), "#8a8a8a", 1.2),
          line(A, P, "#17795e", 1.4, "4 3"), line(P, B, "#17795e", 1.4, "4 3"),
          line(A, B, "#0f5c46", 2.0, None),
          dot(A), dot(B),
          label(A, "A(-3, 1)", -10, 14, "end"), label(B, "B(1, 4)", 9, -9, "start"),
          free((2.0, 2.5), "3", 11, 4, "start", 11),
          free((-1.0, 1.0), "4", -2, -9, "middle", 11),
          free((0, 0), "O", -9, 13, "end", 11),
          free((4.4, -0.35), "x", 4, 10, "start", 11),
          free((0.25, 5.0), "y", 4, -4, "start", 11)]
    return render_fig(sh, 26)


def fig_m14():
    """이등변삼각형 ABC, AB=AC=13, BC=10 → 높이 12, 넓이 60."""
    B, C = (0, 0), (10, 0)
    A = (5, 12)
    H = (5, 0)
    assert close(_len(_sub(A, B)), 13) and close(_len(_sub(A, C)), 13) and close(_len(_sub(A, H)), 12)
    sh = [poly([A, B, C]), line(A, H, "#17795e", 1.4, "4 3"), right(H, A, C),
          dot(A), dot(B), dot(C), dot(H),
          label(A, "A", 0, -12), label(B, "B", -11, 10, "end"), label(C, "C", 11, 10, "start"),
          label(H, "H", 0, 18),
          free(_mul(_add(A, B), 0.5), "13 cm", -12, 4, "end", 11),
          free(_mul(_add(A, C), 0.5), "13 cm", 12, 4, "start", 11),
          dim(B, C, "10 cm")]
    return render_fig(sh, 16)


# ─────────────────────────────── 문제 데이터 ───────────────────────────────

KOR = [
    dict(no=1, pts=4, meta="3단원 (1) 피동 표현 · 피동을 만드는 방법",
         stem="<보기>의 ㉠~㉢에 해당하는 예를 옳게 짝지은 것은?",
         passage="피동을 만드는 방법에는 세 가지가 있다.<br>㉠ 접사 ‘-이-, -히-, -리-, -기-’를 붙인다.<br>㉡ ‘하다’를 ‘되다’로 바꾼다.<br>㉢ 어간에 ‘-아/어지다’를 붙인다.",
         choices=["㉠ 잡히다 － ㉡ 발견되다 － ㉢ 만들어지다",
                  "㉠ 발견되다 － ㉡ 잡히다 － ㉢ 만들어지다",
                  "㉠ 만들어지다 － ㉡ 잡히다 － ㉢ 발견되다",
                  "㉠ 잡히다 － ㉡ 만들어지다 － ㉢ 발견되다",
                  "㉠ 보이다 － ㉡ 잡히다 － ㉢ 전해지다"],
         ans=0,
         exp="㉠은 접사에 의한 피동으로 ‘잡다 → 잡히-’가, ㉡은 ‘하다’가 ‘되다’로 바뀌는 피동으로 ‘발견하다 → 발견되다’가, ㉢은 ‘-아/어지다’가 붙는 피동으로 ‘만들다 → 만들어지다’가 알맞다.",
         tip="접사 피동은 ‘-이·-히·-리·-기’, ‘하다’ 동사는 ‘되다’, 나머지는 ‘-아/어지다’로 기억합니다."),

    dict(no=2, pts=4, meta="3단원 (1) 피동 표현 · 피동문을 능동문으로",
         stem="피동문 ‘도둑이 경찰관에게 잡혔다.’를 능동문으로 바꾼 것으로 옳은 것은?",
         choices=["경찰관이 도둑을 잡았다.",
                  "경찰관이 도둑에게 잡혔다.",
                  "도둑이 경찰관을 잡았다.",
                  "경찰관이 도둑을 잡혔다.",
                  "도둑이 경찰관에게 잡았다."],
         ans=0,
         exp="피동문에서 동작을 입는 대상은 ‘도둑’, 동작을 하는 주체는 ‘경찰관’이다. 능동문으로 바꾸면 주체인 경찰관이 주어가 되고, 대상인 도둑이 목적어가 되어 ‘경찰관이 도둑을 잡았다.’가 된다.",
         tip="피동문 → 능동문: ‘~에게’ 앞의 주체를 주어로 올리고, 피동문의 주어를 목적어로 내립니다."),

    dict(no=3, pts=5, meta="3단원 (1) 피동 표현 · 이중 피동",
         stem="다음 중 피동 표현을 바르게 쓴 문장은?",
         choices=["그 일은 오래전에 잊혀졌다.",
                  "그 모습이 지금도 눈앞에 보여진다.",
                  "회의는 내일 오후에 되어집니다.",
                  "이 책은 1920년에 쓰여졌다.",
                  "이 책은 1920년에 쓰였다."],
         ans=4,
         exp="이미 피동인 ‘잊히다·보이다·되다·쓰이다’에 ‘-아/어지다’를 또 붙이면 이중 피동이 되어 잘못된 표현이 된다. ⑤의 ‘쓰였다’는 ‘쓰이다’의 활용형으로 바르다. ①은 ‘잊혔다’, ②는 ‘보인다’, ③은 ‘됩니다’, ④는 ‘쓰였다’로 고쳐야 한다.",
         tip="잊혀지다·보여지다·되어지다·쓰여지다·잡혀지다 — 모두 이중 피동입니다."),

    dict(no=4, pts=5, meta="3단원 (1) 피동 표현 · 피동 표현의 효과",
         stem="피동 표현을 사용할 때의 효과로 적절하지 않은 것은?",
         choices=["행위를 하는 주체를 드러내지 않을 수 있다.",
                  "동작을 입는 대상인 주어를 부각할 수 있다.",
                  "누가 한 일인지 분명히 밝혀 책임 소재를 또렷하게 한다.",
                  "주체의 의도와 상관없이 저절로 일어난 일처럼 보이게 할 수 있다.",
                  "책임을 흐리려는 의도가 드러나기도 한다."],
         ans=2,
         exp="피동 표현은 행위의 주체를 드러내지 않아 누가 한 일인지 흐려지고, 책임 소재가 불분명해질 수 있다. ③처럼 책임을 또렷하게 밝혀 주는 것은 피동 표현의 효과가 아니다.",
         tip="피동의 효과는 주체 숨김 · 대상 부각 · 저절로 일어난 일처럼 보임, 그리고 그에 따른 책임 회피입니다."),

    dict(no=5, pts=4, meta="3단원 (1) 인용 표현 · 직접 인용과 간접 인용",
         stem="다음 중 직접 인용을 사용한 문장은?",
         choices=["그는 자기가 내일 오겠다고 말했다.",
                  "그는 내일 오겠냐고 물었다.",
                  "“내일 같이 가자.”라고 말했다.",
                  "선생님은 우리에게 앉으라고 하셨다.",
                  "그녀는 거기로 가겠다고 했다."],
         ans=2,
         exp="직접 인용은 원말을 그대로 옮기며 큰따옴표를 쓰고 ‘라고/하고’를 붙인다. ③은 큰따옴표 안에 원말을 그대로 두었으므로 직접 인용이다. ①·④·⑤는 인칭·지시어를 화자에 맞게 바꾼 간접 인용이고, ②도 어말 어미를 ‘-냐고’로 바꾼 간접 인용이다.",
         tip="큰따옴표 + ‘라고/하고’면 직접 인용, 따옴표 없이 ‘-다고/-냐고/-자고/-(으)라고’면 간접 인용입니다."),

    dict(no=6, pts=5, meta="3단원 (1) 인용 표현 · 간접 인용으로 바꾸기",
         stem="직접 인용문 ‘지수는 “나는 어제 여기에서 그 책을 보았다.”라고 말했다.’를 간접 인용문으로 바꾼 것으로 옳은 것은?",
         choices=["지수는 자기가 전날 여기에서 그 책을 보았다고 말했다.",
                  "지수는 자기가 어제 거기에서 그 책을 보았다고 말했다.",
                  "지수는 자기가 전날 거기에서 그 책을 보았다고 말했다.",
                  "지수는 자기가 그날 거기에서 그 책을 보았다고 말했다.",
                  "지수는 자기가 다음 날 거기에서 그 책을 보았다고 말했다."],
         ans=2,
         exp="간접 인용에서는 인칭은 ‘나 → 자기’, 시간은 ‘어제 → 전날’, 지시 표현은 ‘여기 → 거기’로 바꾸고 어말 어미를 ‘-다고’로 맺는다. 따라서 ‘지수는 자기가 전날 거기에서 그 책을 보았다고 말했다.’가 옳다.",
         tip="내일 → 다음 날, 오늘 → 그날, 어제 → 전날, 여기 → 거기, 이것 → 그것."),

    dict(no=7, pts=5, meta="3단원 (1) 인용 표현 · 인용문의 어말 어미",
         stem="다음을 간접 인용으로 바꿀 때 빈칸에 알맞은 것은?",
         passage="선생님께서 “내일까지 보고서를 내라.”라고 하셨다.<br>→ 선생님께서 내일까지 보고서를 ( ______ ) 하셨다.",
         choices=["낸다고", "내냐고", "내자고", "내라고", "내려고"],
         ans=3,
         exp="원말이 ‘내라’인 명령문이므로 간접 인용에서는 ‘-(으)라고’를 써서 ‘내라고 하셨다.’가 된다. ‘-다고’는 평서문, ‘-냐고’는 의문문, ‘-자고’는 청유문에 쓴다.",
         tip="평서 -다고 / 의문 -냐고 / 청유 -자고 / 명령 -(으)라고."),

    dict(no=8, pts=6, meta="3단원 (1) 인용 표현 · 간접 인용과 높임 표현",
         stem="직접 인용문을 간접 인용문으로 바꾼 것으로 옳은 것은?",
         passage="아버지께서 “할아버지가 오신다.”라고 하셨다.",
         choices=["아버지께서 할아버지가 오신다고 하셨다.",
                  "아버지께서 할아버지가 온다고 하셨다.",
                  "아버지께서 할아버지가 오시냐고 하셨다.",
                  "아버지가 할아버지가 온다고 했다.",
                  "아버지께서 할아버지가 오라고 하셨다."],
         ans=1,
         exp="간접 인용에서는 인용문 안의 높임 표현을 쓰지 않는다. ‘오신다’는 간접 인용에서 ‘온다’가 되므로 ‘할아버지가 온다고 하셨다.’가 옳다. 다만 인용하는 문장의 주어인 아버지는 ‘아버지께서 … 하셨다’로 그대로 높여 쓴다.",
         tip="직접 인용 ‘오신다’ → 간접 인용 ‘온다’, ‘오시라고’ → ‘오라고’처럼, 인용문 안의 높임은 간접 인용에서 없앱니다."),

    dict(no=9, pts=4, meta="3단원 (2) 갈등을 조정하는 대화 · 갈등의 원인",
         stem="<보기>의 (가)~(다)에 나타난 갈등의 원인을 옳게 연결한 것은?",
         passage="(가) 형은 공부가 먼저라고 생각하고, 동생은 운동이 더 중요하다고 생각해 매일 다툰다.<br>(나) 친구가 내 말을 잘못 알아듣고 화를 냈다.<br>(다) 두 팀이 하나뿐인 회의실을 쓰려고 서로 먼저 가겠다고 한다.",
         choices=["(가) 가치관 차이 － (나) 오해 － (다) 한정된 자원 경쟁",
                  "(가) 오해 － (나) 가치관 차이 － (다) 감정의 충돌",
                  "(가) 한정된 자원 경쟁 － (나) 오해 － (다) 가치관 차이",
                  "(가) 가치관 차이 － (나) 한정된 자원 경쟁 － (다) 오해",
                  "(가) 감정의 충돌 － (나) 한정된 자원 경쟁 － (다) 오해"],
         ans=0,
         exp="(가)는 무엇이 더 중요한가에 대한 생각이 달라 생긴 갈등이므로 가치관 차이, (나)는 말을 잘못 알아들어 생긴 갈등이므로 오해, (다)는 하나뿐인 회의실을 두고 벌이는 갈등이므로 한정된 자원(이해관계) 경쟁이다.",
         tip="갈등의 원인은 가치관 차이 · 감정의 충돌 · 오해와 잘못된 정보 · 한정된 자원 경쟁으로 나누어 봅니다."),

    dict(no=10, pts=5, meta="3단원 (2) 갈등을 조정하는 대화 · 해결 과정",
         stem="대화로 갈등을 해결하는 과정을 순서대로 바르게 나열한 것은?",
         choices=["문제 상황 확인 → 서로의 감정·욕구 들어 주기 → 대안 찾기 → 합의하고 실천하기",
                  "서로의 감정·욕구 들어 주기 → 문제 상황 확인 → 합의하고 실천하기 → 대안 찾기",
                  "대안 찾기 → 문제 상황 확인 → 서로의 감정·욕구 들어 주기 → 합의하고 실천하기",
                  "문제 상황 확인 → 대안 찾기 → 합의하고 실천하기 → 서로의 감정·욕구 들어 주기",
                  "합의하고 실천하기 → 문제 상황 확인 → 대안 찾기 → 서로의 감정·욕구 들어 주기"],
         ans=0,
         exp="갈등을 해결하는 대화는 ① 무엇이 문제인지 사실과 감정을 확인하고, ② 서로의 감정과 욕구를 공감적으로 들어 준 뒤, ③ 둘 다 만족할 대안을 함께 찾고, ④ 합의한 것을 실천하는 순서로 진행된다.",
         tip="확인 → 공감 → 대안 → 합의, 네 단계로 외워 두세요."),

    dict(no=11, pts=5, meta="3단원 (2) 갈등을 조정하는 대화 · 조정자의 역할",
         stem="갈등을 조정하는 사람의 역할로 적절하지 않은 것은?",
         choices=["양쪽의 이야기를 공정하게 듣고 같은 시간을 준다.",
                  "상대에 대한 감정을 인정하되 어느 한쪽 편을 들지 않는다.",
                  "둘 다 만족할 수 있는 공통의 목표를 찾아 제시한다.",
                  "자기 생각과 비슷한 쪽의 주장을 대신 정리해 준다.",
                  "해결의 책임은 갈등 당사자들이 지도록 남겨 둔다."],
         ans=3,
         exp="조정자는 어느 한쪽 편도 들지 않고 양쪽이 스스로 해결하도록 돕는 사람이다. ④처럼 한쪽 주장을 대신 정리해 주면 편을 드는 것이 되어 조정자의 역할에 어긋난다.",
         tip="조정자는 판정자가 아니라 대화가 이어지도록 돕는 진행자입니다."),

    dict(no=12, pts=5, meta="3단원 (2) 갈등을 조정하는 대화 · 공감적 듣기",
         stem="다음 대화의 ㉠에 들어갈 말로 가장 적절한 것은?",
         passage="민서: 우리 조에서 나만 발표 자료를 만들었어. 너무 억울하고 속상해.<br>준영: ( ㉠ )<br>민서: 맞아, 나도 같이 나누고 싶었는데 혼자 다 하려니 힘들었어.",
         choices=["너는 항상 혼자 다 하려고 하잖아.",
                  "그럼 이번 발표는 네가 다 하면 되겠네.",
                  "자료를 혼자 다 만드느라 많이 힘들었구나.",
                  "내가 작년에 발표했을 때도 그랬어.",
                  "발표는 원래 준비할 게 많은 거야."],
         ans=2,
         exp="민서가 ‘혼자 다 만들어 억울하고 속상하다’고 말했으므로, 그 감정을 헤아려 되짚어 주는 말이 공감적 듣기에 알맞다. ①은 비난, ②는 무시, ④는 화제 전환, ⑤는 판단하고 가르치는 말이다.",
         tip="공감적 듣기는 판단을 미루고 상대의 감정을 먼저 확인해 주는 것입니다."),

    dict(no=13, pts=6, meta="3단원 (2) 갈등을 조정하는 대화 · 나 전달법",
         stem="다음 말을 ‘나 전달법’으로 바꾼 것으로 가장 적절한 것은?",
         passage="“너는 왜 맨날 늦어? 너 때문에 내가 얼마나 기다렸는지 알아?”",
         choices=["너는 시간 약속을 지킬 줄 모르는 사람이야.",
                  "나는 네가 늦을 때마다 기다리는 게 지치고 서운해. 다음부터는 늦을 것 같으면 10분 전에 알려 줬으면 좋겠어.",
                  "나는 기다려도 괜찮아. 얼마든지 늦어.",
                  "너는 늦을 거면 아예 오지 마.",
                  "사람은 누구나 늦을 수 있으니까 괜찮아."],
         ans=1,
         exp="나 전달법은 상대를 비난하지 않고 사실, 나의 감정, 나의 요구를 차례로 말한다. ②는 ‘늦을 때(사실) → 지치고 서운해(감정) → 미리 알려 줬으면(요구)’의 짜임을 갖추었다. ①④는 비난, ③⑤는 속마음을 감춘 말이다.",
         tip="나 전달법 = 사실 + 나의 감정 + 나의 요구. ‘너는 ~’이 아니라 ‘나는 ~할 때’로 시작합니다."),

    dict(no=14, pts=5, meta="3단원 (2) 갈등을 조정하는 대화 · 갈등을 보는 관점",
         stem="갈등에 대한 설명으로 옳은 것은?",
         choices=["갈등은 언제나 관계를 나쁘게 만들기 때문에 피해야 한다.",
                  "갈등은 서로의 차이를 확인하고 문제를 해결하며 관계를 성장시키는 계기가 될 수 있다.",
                  "갈등이 생기면 감정을 드러내지 않고 참는 것이 가장 좋다.",
                  "갈등의 원인은 언제나 상대방의 잘못이다.",
                  "갈등은 두 사람의 이해관계가 완전히 같을 때 생긴다."],
         ans=1,
         exp="갈등은 가치관·이해관계·욕구가 달라 생기지만, 대화로 풀어 가면 서로를 이해하고 더 나은 해결책을 찾는 계기가 될 수 있다. 감정을 참기만 하거나 원인을 상대에게만 돌리면 갈등은 커진다.",
         tip="갈등은 없애야 할 것이 아니라 조정해 가야 할 것입니다."),

    dict(no=15, pts=4, meta="4단원 (1) 점검하고 조정하며 읽기 · 읽기 전",
         stem="글을 읽기 전에 점검하는 활동으로 가장 적절한 것은?",
         choices=["제목과 차례를 보고 어떤 내용일지 예측해 본다.",
                  "문단마다 중심 생각을 한 문장으로 정리한다.",
                  "모르는 낱말의 뜻을 사전에서 찾는다.",
                  "글의 구조를 처음－가운데－끝으로 정리한다.",
                  "앞에서 한 예측이 맞았는지 확인한다."],
         ans=0,
         exp="읽기 전에는 제목·표지·차례·그림을 보고 내용을 예측하고, 무엇을 알기 위해 읽는지 목적을 정한다. ②③⑤는 읽는 중에, ④는 읽은 뒤에 하는 활동이다.",
         tip="읽기 전 = 예측·목적 정하기, 읽는 중 = 점검·조정, 읽은 뒤 = 요약·정리."),

    dict(no=16, pts=5, meta="4단원 (1) 점검하고 조정하며 읽기 · 막혔을 때의 조정",
         stem="글을 읽는 중 ‘문단의 중심 생각이 잡히지 않고 앞에서 읽은 내용도 기억나지 않는다.’와 같은 어려움이 생겼을 때, 조정 전략으로 적절하지 않은 것은?",
         choices=["읽는 속도를 늦추고 그 문단을 다시 읽는다.",
                  "접속어와 소제목을 표시하며 글의 구조를 파악한다.",
                  "앞 문단으로 돌아가 내용을 확인한다.",
                  "중요한 문장에 표시하며 읽는 양을 나눈다.",
                  "내용을 확인하지 않고 더 빨리 읽어 끝까지 넘긴다."],
         ans=4,
         exp="이해가 되지 않을 때는 속도를 늦추어 다시 읽거나, 앞 문단으로 돌아가거나, 구조를 표시하며 읽는 것이 알맞다. ⑤처럼 내용을 확인하지 않고 빨리 넘기면 이해가 더 어려워진다.",
         tip="막혔을 때는 ‘멈추고 → 되돌아가고 → 표시하며’ 읽습니다."),

    dict(no=17, pts=6, meta="4단원 (1) 점검하고 조정하며 읽기 · 요약하기",
         stem="위 글의 중심 내용을 한 문장으로 요약한 것으로 가장 적절한 것은?",
         passage="도시 열섬 현상은 도시의 기온이 주변 지역보다 높아지는 현상이다. 아스팔트와 콘크리트는 낮 동안 열을 머금었다가 밤에도 천천히 내보내고, 높은 건물은 바람의 흐름을 막는다. 그래서 도시는 한여름에 주변 지역보다 기온이 몇 도씩 높아진다. 독일 슈투트가르트는 건물 사이로 바람이 지나갈 길을 열어 두었고, 그 결과 여름철 더위가 크게 줄었다. 우리 동네도 이 사례를 참고해 바람길을 확보할 필요가 있다.",
         choices=["도시 열섬 현상의 원인을 알고 우리 동네도 바람길 확보에 힘써야 한다.",
                  "독일의 건물은 우리나라의 건물보다 낮게 지어졌다.",
                  "아스팔트는 건물을 짓는 데 쓰이는 대표적인 재료이다.",
                  "도시의 인구가 늘면 아파트가 많이 지어진다.",
                  "여름철에는 에어컨을 오래 켜 두는 것이 좋다."],
         ans=0,
         exp="글은 도시 열섬 현상이 생기는 원인(아스팔트·콘크리트, 건물)을 설명하고, 슈투트가르트의 바람길 사례를 근거로 우리 동네에도 바람길이 필요하다고 마무리한다. 이 두 내용을 함께 담은 ①이 중심 내용이다.",
         tip="요약은 ‘원인·근거 + 글쓴이가 하려는 말’을 한 문장에 함께 담아야 합니다."),

    dict(no=18, pts=5, meta="4단원 (2) 현실을 재현하는 매체 자료 · 카메라와 화면",
         stem="매체 자료의 표현 방식에 대한 설명으로 옳지 않은 것은?",
         choices=["인물을 아래에서 위로 올려다보게 찍으면 위압적이고 힘 있어 보인다.",
                  "인물을 위에서 아래로 내려다보게 찍으면 약하고 작아 보인다.",
                  "클로즈업은 인물의 표정과 감정을 자세히 드러내는 데 효과적이다.",
                  "풀샷은 인물과 주변 공간의 관계를 함께 보여 준다.",
                  "같은 사건이라면 어떤 앵글로 찍든 보는 이가 받는 느낌은 같다."],
         ans=4,
         exp="카메라의 앵글과 화면 크기는 보는 이의 느낌을 바꾼다. 올려다보면 위압적, 내려다보면 약하게 보이고, 클로즈업은 감정, 풀샷은 공간과의 관계를 드러낸다. 따라서 ⑤는 옳지 않다.",
         tip="매체 언어 = 카메라(앵글·화면 크기·움직임) + 소리 + 편집."),

    dict(no=19, pts=6, meta="4단원 (2) 현실을 재현하는 매체 자료 · 소리와 편집",
         stem="<표>는 같은 사건을 다룬 두 영상 자료의 표현 방식을 정리한 것이다. 이에 대한 설명으로 가장 적절한 것은?",
         table="<div class=\"tablewrap\"><table><tr><th>구분</th><th>(가) 뉴스 보도 영상</th><th>(나) 유튜브 영상</th></tr>"
               "<tr><td>배경 음악</td><td>사용하지 않음</td><td>긴장감을 높이는 음악</td></tr>"
               "<tr><td>자막</td><td>날짜·장소 등 사실 정보만</td><td>“충격!”, “위험!” 등 감정적 표현</td></tr>"
               "<tr><td>편집</td><td>사건이 일어난 순서대로</td><td>같은 장면을 반복하고 느리게 보여 줌</td></tr></table></div>",
         choices=["(가)는 배경 음악이 없어 지루하므로 사실을 전달하지 못한다.",
                  "(나)는 감정을 자극하는 음악과 편집을 사용해 사실을 과장할 수 있으므로, 사실을 담담하게 전하는 (가)가 상대적으로 믿을 만하다.",
                  "(나)는 같은 장면을 반복해 보여 주므로 사실을 더 정확하게 전달한다.",
                  "(가)는 자막을 쓰지 않아 무슨 내용인지 알 수 없다.",
                  "(가)와 (나)는 표현 방식만 다를 뿐 제작 의도는 같다."],
         ans=1,
         exp="(나)는 긴장감 있는 음악, 감정을 자극하는 자막, 같은 장면의 반복과 느린 화면으로 보는 이의 감정을 흔들어 사실을 과장할 수 있다. (가)는 사실 정보만 담담하게 전하므로 상대적으로 신뢰할 만하다.",
         tip="소리와 편집은 사실을 그대로 두지 않고 보는 이의 느낌을 바꾸는 장치입니다."),

    dict(no=20, pts=6, meta="4단원 (2) 현실을 재현하는 매체 자료 · 자료 평가",
         stem="위 글을 읽고 이 영상 자료를 평가한 것으로 가장 적절한 것은?",
         passage="한 유명 맛집 소개 영상은 음식에서 김이 오르는 장면을 여러 번 반복해 보여 주고, 단골 손님의 극찬 인터뷰를 길게 내보냈다. 영상의 마지막에는 ‘이 영상은 광고를 의뢰받아 제작되었습니다.’라는 자막이 잠깐 지나갔다.",
         choices=["음식 장면이 생생하므로 현실을 그대로 옮긴 영상이다.",
                  "단골 손님의 인터뷰가 길어서 내용을 믿을 수 있다.",
                  "광고임을 거의 밝히지 않고 유리한 장면만 골라 재현했으므로, 다른 자료와 교차해 확인할 필요가 있다.",
                  "자막이 있으므로 영상의 내용은 모두 사실이다.",
                  "같은 장면을 반복한 것은 시간의 흐름을 정확히 보여 주기 위해서이다."],
         ans=2,
         exp="매체 자료는 현실을 그대로 옮기는 것이 아니라 제작자가 보여 줄 것과 생략할 것을 선택한 결과이다. 이 영상은 광고임을 사실상 숨기고 유리한 장면만 반복했으므로, 다른 자료와 교차해 확인해야 한다.",
         tip="신뢰성은 출처·제작 목적·감정 자극 여부·다른 자료와의 차이로 따져 봅니다."),
]

MAT = [
    dict(no=1, pts=4, meta="7단원 01. 도형의 닮음 · 겉넓이와 부피의 비",
         stem="닮음비가 2 : 3인 두 닮은 직육면체 A, B가 있다. A의 겉넓이가 24 cm²일 때, B의 겉넓이는?",
         choices=["36 cm²", "48 cm²", "54 cm²", "60 cm²", "72 cm²"],
         ans=2,
         exp="닮음비가 2 : 3이면 겉넓이의 비는 2² : 3² = 4 : 9이다. A의 겉넓이가 24 cm²이므로 B의 겉넓이는 24 × 9/4 = 54 cm²이다.",
         tip="닮음비 m : n → 둘레 m : n, 겉넓이(넓이) m² : n², 부피 m³ : n³."),

    dict(no=2, pts=5, meta="7단원 01. 도형의 닮음 · 삼각형의 닮음 조건",
         stem="다음 조건만으로 △ABC ∽ △DEF임을 알 수 없는 것은?",
         choices=["AB : DE = BC : EF = CA : FD",
                  "AB : DE = BC : EF이고 ∠B = ∠E",
                  "∠A = ∠D이고 ∠B = ∠E",
                  "AB : DE = CA : FD이고 ∠A = ∠D",
                  "AB : DE = BC : EF이고 ∠A = ∠D"],
         ans=4,
         exp="①은 SSS, ②는 두 변의 비와 그 끼인각(∠B와 ∠E)이 같으므로 SAS, ③은 AA, ④는 두 변 AB·CA의 비와 그 끼인각(∠A와 ∠D)이 같으므로 SAS이다. ⑤는 ∠A가 두 변 AB, BC의 끼인각이 아니므로 닮음임을 알 수 없다.",
         tip="SAS는 반드시 ‘끼인각’이어야 합니다. 끼인각이 아니면 닮음이 아닙니다."),

    dict(no=3, pts=5, meta="7단원 01. 도형의 닮음 · 직각삼각형의 닮음",
         stem="그림과 같이 ∠A = 90°인 직각삼각형 ABC에서 빗변 BC에 내린 수선의 발을 H라 하자. BH = 4 cm, HC = 9 cm일 때, AH의 길이는?",
         fig=fig_m3(),
         choices=["5 cm", "6 cm", "7 cm", "8 cm", "10 cm"],
         ans=1,
         exp="△ABH ∽ △CAH이므로 AH² = BH × HC가 성립한다. AH² = 4 × 9 = 36이므로 AH = 6 cm이다.",
         tip="직각삼각형의 수선: AH² = BH × CH, AB² = BH × BC, AC² = CH × CB."),

    dict(no=4, pts=6, meta="7단원 01. 도형의 닮음 · 직각삼각형의 닮음",
         stem="그림과 같이 ∠A = 90°인 직각삼각형 ABC에서 빗변 BC에 내린 수선의 발을 H라 하자. BH = 9 cm, HC = 16 cm일 때, AB의 길이는?",
         fig=fig_m4(),
         choices=["12 cm", "13 cm", "15 cm", "16 cm", "20 cm"],
         ans=2,
         exp="△ABH ∽ △CBA이므로 AB² = BH × BC이다. BC = 9 + 16 = 25 cm이므로 AB² = 9 × 25 = 225, AB = 15 cm이다.",
         tip="수선을 내리면 △ABH ∽ △CBA. AB는 BH와 전체 빗변 BC의 곱으로 구합니다."),

    dict(no=5, pts=4, meta="7단원 02. 닮음의 활용 · 삼각형과 평행선",
         stem="그림과 같이 △ABC에서 점 D, E가 각각 변 AB, AC 위에 있고 DE ∥ BC이다. AD : DB = 3 : 2이고 DE = 6 cm일 때, BC의 길이는?",
         fig=fig_m5(),
         choices=["8 cm", "9 cm", "10 cm", "12 cm", "15 cm"],
         ans=2,
         exp="AD : DB = 3 : 2이므로 AD : AB = 3 : 5이다. DE ∥ BC이므로 △ADE ∽ △ABC이고 닮음비는 3 : 5이다. DE : BC = 3 : 5에서 6 : BC = 3 : 5, BC = 10 cm이다.",
         tip="AD : DB = 3 : 2일 때 닮음비는 3 : 5(전체 변의 비)입니다. 3 : 2를 그대로 쓰지 않도록 주의!"),

    dict(no=6, pts=5, meta="7단원 02. 닮음의 활용 · 평행선 사이의 선분의 비",
         stem="그림과 같이 세 직선 l, m, n이 서로 평행할 때, x의 값은?",
         fig=fig_m6(),
         choices=["7 cm", "8 cm", "9 cm", "10 cm", "12 cm"],
         ans=2,
         exp="l ∥ m ∥ n이면 두 직선 위에서 잘린 선분의 길이의 비가 같다. 따라서 4 : 6 = 6 : x이고, 4x = 36에서 x = 9 cm이다.",
         tip="평행선 사이의 선분: a : b = a′ : b′ (비례식으로 풀면 됩니다)."),

    dict(no=7, pts=5, meta="7단원 02. 닮음의 활용 · 삼각형의 무게중심",
         stem="그림과 같이 △ABC의 두 중선 AD, BE가 점 G에서 만난다. BG = 8 cm일 때, BE의 길이는?",
         fig=fig_m7(),
         choices=["10 cm", "12 cm", "14 cm", "16 cm", "24 cm"],
         ans=1,
         exp="무게중심 G는 중선을 꼭짓점에서부터 2 : 1로 나눈다. BG : GE = 2 : 1이므로 GE = 8 ÷ 2 = 4 cm이고, BE = BG + GE = 8 + 4 = 12 cm이다.",
         tip="무게중심은 중선을 2 : 1로 나누므로 BG = (2/3)BE, GE = (1/3)BE."),

    dict(no=8, pts=6, meta="7단원 02. 닮음의 활용 · 무게중심과 넓이",
         stem="그림과 같이 점 G가 △ABC의 무게중심이고 △ABC의 넓이가 72 cm²일 때, △GBC의 넓이는?",
         fig=fig_m8(),
         choices=["12 cm²", "18 cm²", "24 cm²", "36 cm²", "48 cm²"],
         ans=2,
         exp="무게중심과 세 꼭짓점을 이으면 삼각형의 넓이가 6등분되고, △GBC = △GCA = △GAB = (1/3)△ABC이다. 따라서 △GBC = 72 ÷ 3 = 24 cm²이다.",
         tip="△GBC · △GCA · △GAB는 각각 전체 넓이의 1/3, 6등분한 작은 삼각형은 각각 1/6."),

    dict(no=9, pts=5, meta="7단원 02. 닮음의 활용 · 축척",
         stem="축척이 1 : 25000인 지도에서 두 지점 사이의 거리가 8 cm로 측정되었다. 실제 두 지점 사이의 거리는?",
         choices=["200 m", "500 m", "1 km", "2 km", "4 km"],
         ans=3,
         exp="실제 거리 = 8 cm × 25000 = 200000 cm이다. 200000 cm = 2000 m = 2 km이므로 실제 거리는 2 km이다.",
         tip="축척은 지도에서의 길이 : 실제 길이입니다. 100 cm = 1 m, 1000 m = 1 km로 바꿔 줍니다."),

    dict(no=10, pts=4, meta="7단원 02. 닮음의 활용 · 닮은 입체도형",
         stem="닮음비가 1 : 3인 두 그릇 A, B가 있다. A에 물을 가득 채우는 데 5분이 걸린다면, 같은 수도꼭지로 B에 물을 가득 채우는 데 걸리는 시간은?",
         choices=["15분", "45분", "60분", "135분", "180분"],
         ans=3,
         exp="닮음비가 1 : 3이면 부피의 비는 1³ : 3³ = 1 : 27이다. 같은 시간에 담기는 물의 양이 같으므로 걸리는 시간도 부피에 비례하여 5 × 27 = 135분이다.",
         tip="물을 채우는 시간·무게는 부피비(닮음비의 세제곱)로 계산합니다."),

    dict(no=11, pts=5, meta="7단원 03. 피타고라스 정리 · 삼각형의 모양 판별",
         stem="세 변의 길이가 각각 5 cm, 6 cm, 8 cm인 삼각형은?",
         choices=["예각삼각형", "직각삼각형", "둔각삼각형", "두 변의 길이가 같은 삼각형", "삼각형을 만들 수 없다"],
         ans=2,
         exp="가장 긴 변이 8 cm이므로 8² = 64와 5² + 6² = 25 + 36 = 61을 비교한다. 64 > 61이므로 이 삼각형은 둔각삼각형이다.",
         tip="가장 긴 변 c: c² < a²+b² 예각 / c² = a²+b² 직각 / c² > a²+b² 둔각."),

    dict(no=12, pts=5, meta="7단원 03. 피타고라스 정리 · 자주 나오는 피타고라스 수",
         stem="세 변의 길이가 각각 7 cm, 24 cm, 25 cm인 직각삼각형의 넓이는?",
         choices=["56 cm²", "84 cm²", "150 cm²", "168 cm²", "300 cm²"],
         ans=1,
         exp="7² + 24² = 49 + 576 = 625 = 25²이므로 빗변의 길이는 25 cm이고, 나머지 두 변 7 cm와 24 cm가 직각을 낀 두 변이다. 넓이 = (1/2) × 7 × 24 = 84 cm²이다.",
         tip="7-24-25는 3-4-5, 5-12-13, 8-15-17과 함께 자주 나오는 피타고라스 수입니다."),

    dict(no=13, pts=5, meta="7단원 03. 피타고라스 정리 · 두 점 사이의 거리",
         stem="좌표평면 위의 두 점 A(-3, 1), B(1, 4) 사이의 거리는?",
         fig=fig_m13(),
         choices=["3", "4", "5", "6", "√34"],
         ans=2,
         exp="AB = √{(1 - (-3))² + (4 - 1)²} = √(4² + 3²) = √25 = 5이다.",
         tip="두 점 사이의 거리 = √{(x₂-x₁)² + (y₂-y₁)²}. 그림처럼 직각삼각형을 만들어도 같은 값입니다."),

    dict(no=14, pts=6, meta="7단원 03. 피타고라스 정리 · 넓이 구하기",
         stem="그림과 같이 AB = AC = 13 cm, BC = 10 cm인 이등변삼각형 ABC의 넓이는?",
         fig=fig_m14(),
         choices=["60 cm²", "65 cm²", "120 cm²", "130 cm²", "169 cm²"],
         ans=0,
         exp="꼭짓점 A에서 BC에 내린 수선의 발을 H라 하면 BH = 10 ÷ 2 = 5 cm이다. 직각삼각형 ABH에서 AH² = 13² - 5² = 169 - 25 = 144이므로 AH = 12 cm이다. 넓이 = (1/2) × 10 × 12 = 60 cm²이다.",
         tip="이등변삼각형은 꼭짓점에서 밑변에 수선을 내려 직각삼각형 두 개로 나누는 것이 첫 단계입니다."),

    dict(no=15, pts=5, meta="8단원 01. 경우의 수 · 숫자 카드",
         stem="숫자 카드 0, 1, 2, 3이 각각 한 장씩 있다. 이 중 3장을 골라 한 줄로 놓아 만들 수 있는 세 자리 자연수의 개수는? (같은 카드는 한 번만 사용)",
         choices=["12개", "16개", "18개", "24개", "27개"],
         ans=2,
         exp="백의 자리에는 0이 올 수 없으므로 1, 2, 3의 3가지, 십의 자리에는 남은 3장 중 3가지, 일의 자리에는 남은 2장 중 2가지가 온다. 따라서 3 × 3 × 2 = 18개이다.",
         tip="0이 들어 있는 카드 문제는 맨 앞자리에 0이 오는 경우를 반드시 빼야 합니다."),

    dict(no=16, pts=5, meta="8단원 01. 경우의 수 · 짝수 만들기",
         stem="숫자 카드 1, 2, 3, 4, 5가 각각 한 장씩 있다. 이 중 3장을 골라 한 줄로 놓아 만들 수 있는 세 자리 짝수의 개수는? (같은 카드는 한 번만 사용)",
         choices=["12개", "18개", "24개", "30개", "60개"],
         ans=2,
         exp="짝수는 일의 자리가 2 또는 4일 때 만들어진다. 일의 자리가 2인 경우와 4인 경우 각각 백의 자리 4가지, 십의 자리 3가지를 고를 수 있으므로 4 × 3 = 12가지씩이다. 따라서 2 × 12 = 24개이다.",
         tip="짝수는 끝자리(0, 2, 4, 6, 8)를 먼저 정하고 나머지 자리를 세는 것이 편합니다."),

    dict(no=17, pts=5, meta="8단원 01. 경우의 수 · 여사건",
         stem="서로 다른 두 개의 주사위를 동시에 던질 때, 적어도 한 개의 주사위에서 3의 눈이 나오는 경우의 수는?",
         choices=["6가지", "10가지", "11가지", "12가지", "25가지"],
         ans=2,
         exp="전체 경우의 수는 6 × 6 = 36가지이다. 3의 눈이 한 번도 나오지 않는 경우는 나머지 5가지 눈만 나오는 경우이므로 5 × 5 = 25가지이다. 따라서 여사건을 이용하면 36 - 25 = 11가지이다.",
         tip="‘적어도 하나’는 여사건(하나도 아닌 경우)을 빼면 빠릅니다."),

    dict(no=18, pts=4, meta="8단원 02. 확률 · 확률의 뜻",
         stem="동전 2개를 동시에 던질 때, 적어도 한 개는 앞면이 나올 확률은?",
         choices=["1/4", "1/3", "1/2", "2/3", "3/4"],
         ans=4,
         exp="동전 2개를 던질 때 일어나는 모든 경우는 (앞, 앞), (앞, 뒤), (뒤, 앞), (뒤, 뒤)의 4가지이다. 적어도 한 개가 앞면인 경우는 앞의 3가지이므로 확률은 3/4이다.",
         tip="동전 n개를 던질 때 전체 경우의 수는 2ⁿ가지입니다."),

    dict(no=19, pts=5, meta="8단원 02. 확률 · 여사건의 확률",
         stem="주사위 한 개를 두 번 던질 때, 나오는 눈의 수의 합이 4 이상일 확률은?",
         choices=["1/12", "1/6", "5/6", "11/12", "35/36"],
         ans=3,
         exp="전체 경우의 수는 36가지이다. 합이 4 미만인 경우, 곧 합이 2 또는 3인 경우는 (1,1), (1,2), (2,1)의 3가지로 확률이 3/36 = 1/12이다. 여사건의 확률이므로 1 - 1/12 = 11/12이다.",
         tip="P(A) = 1 - P(Aᶜ). ‘~ 이상’의 확률은 ‘~ 미만’의 확률을 빼서 구하면 빠릅니다."),

    dict(no=20, pts=6, meta="8단원 02. 확률 · 경우를 세어 확률 구하기",
         stem="서로 다른 두 개의 주사위를 동시에 던질 때, 나오는 두 눈의 수의 차가 2일 확률은?",
         choices=["1/9", "1/6", "2/9", "1/4", "5/18"],
         ans=2,
         exp="전체 경우의 수는 36가지이다. 두 눈의 차가 2인 경우는 (1,3), (2,4), (3,5), (4,6), (3,1), (4,2), (5,3), (6,4)의 8가지이다. 따라서 확률은 8/36 = 2/9이다.",
         tip="두 주사위는 순서쌍 (a, b)로 세야 빠뜨리지 않습니다. 차가 2인 경우는 양쪽 방향을 모두 셉니다."),
]


# ─────────────────────────────── HTML 만들기 ───────────────────────────────


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def q_html(subject, q):
    cir = "①②③④⑤"
    parts = []
    parts.append('<article class="q" data-no="%d" data-ans="%d" data-pts="%d" data-points="%d">'
                 % (q["no"], q["ans"], q["pts"], q["pts"]))
    parts.append('<div class="cardhead"><span class="num">%d</span><span class="meta">[%d점] %s</span></div>'
                 % (q["no"], q["pts"], esc(q["meta"])))
    parts.append('<p class="stem">%s</p>' % q["stem"])
    if q.get("passage"):
        parts.append('<div class="passage">%s</div>' % q["passage"])
    if q.get("table"):
        parts.append(q["table"])
    if q.get("fig"):
        parts.append(figbox(q["fig"]))
    parts.append('<div class="choices" role="group" aria-label="선지">')
    for i, ch in enumerate(q["choices"]):
        cls = "choice correct" if i == q["ans"] else "choice"
        parts.append('<button type="button" class="%s" data-c="%d"><span class="mark">%s</span><span class="txt">%s</span></button>'
                     % (cls, i, cir[i], ch))
    parts.append("</div>")
    parts.append('<div class="fb"><p class="ansline">정답 <span class="cir">%s</span><span class="mine"></span></p>'
                 '<div class="exp"><span class="lbl">해설</span> %s</div>' % (cir[q["ans"]], q["exp"]))
    if q.get("tip"):
        parts.append('<p class="tip">▶ %s</p>' % q["tip"])
    parts.append("</div></article>")
    return "".join(parts)


def load_rest_subject(fname):
    """work/dh2-2-rest/*.json 한 과목을 gen.py 문항 형식(dict)으로 바꾼다."""
    d = json.load(open(os.path.join(REST, fname), encoding="utf-8"))
    qs = []
    for q in d["questions"]:
        qs.append(dict(no=q["no"], pts=q["pts"], meta=q["unit"], stem=q["stem"],
                       passage=q.get("passage"), choices=q["choices"], ans=q["ans"],
                       exp=q["explain"], tip=q.get("tip")))
    y, m, dd = (int(x) for x in d["exam_date"].split("-"))
    wd = "월화수목금토일"[datetime.date(y, m, dd).weekday()]
    return dict(key=d["key"], name=d["subject"], qs=qs,
                desc="1회차와 다른 새 문항 · %d/%d(%s) 시험" % (m, dd, wd))


def section(key, name, desc, qs, active=False):
    tot = sum(q["pts"] for q in qs)
    assert tot == 100, (name, tot)
    assert len(qs) == 20, (name, len(qs))
    out = ['<section class="subject%s" data-key="%s" data-name="%s" data-max="100">'
           % (" active" if active else "", key, name)]
    out.append('<div class="subhead"><h2>%s</h2><p class="subdesc">객관식 %d문항 · 만점 100점 · %s</p></div>'
               % (name, len(qs), desc))
    for q in qs:
        out.append(q_html(name, q))
    out.append("</section>")
    return "\n    ".join(out)


CSS_EXTRA = """
/* ── 도형(인라인 SVG) ── */
.figbox{margin:6px 0 12px;text-align:center}
.fig{width:100%;max-width:340px;height:auto;display:block;margin:0 auto}
.fl{font-family:"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;font-size:12.5px;font-weight:700;fill:#12503f}
.dm{font-family:"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;font-size:10.5px;font-weight:600;fill:#4c6b60}
.fl,.dm{paint-order:stroke;stroke:#fbfaf7;stroke-width:3.4px;stroke-linejoin:round}
.figbox figcaption{font-size:.72rem;color:var(--muted);margin-top:3px}
.badge-km{display:inline-block;font-size:.72rem;font-weight:700;color:#0f5c46;background:#e8f4ef;
  border:1px solid #bfe0d3;border-radius:999px;padding:1px 8px;margin-left:6px;vertical-align:1px}
"""


def main():
    ref = open(REF, encoding="utf-8").read()
    css = max(re.findall(r"<style>(.*?)</style>", ref, re.S), key=len)
    js = re.search(r"<script>(.*?)</script>\s*</body>", ref, re.S).group(1)

    js = js.replace("gaun1_v2_quiz_2026_11", "dh2_v2_2cha_state")
    js = js.replace("gaun1_v2_memo_2026_11", "dh2_v2_2cha_memo")
    js = js.replace("가운중1 2학기 기말 예상문제 2회 (객관식)", "동화중2 2학기 2차 예상문제 (2회)")
    js = js.replace("[가운중1 웹 시험지 2회 결과]", "[동화중2 2차-2회] 웹 시험지 결과")
    js = js.replace("kind: 'gaun1-quiz-result', school: '가운중1 (2회)'",
                    "kind: 'dh2-2cha-quiz-result', school: '동화중2 2차 (2회)'")
    js = js.replace("도원", "예원")
    assert "gaun1" not in js and "가운중" not in js and "도원" not in js, "치환 누락"

    subs = [dict(key="korean", name="국어", desc="1회차와 다른 새 문항", qs=KOR, active=True),
            dict(key="math", name="수학", desc="1회차와 다른 새 문항", qs=MAT)]
    subs += [load_rest_subject(f) for f in REST_FILES]
    keys = [s["key"] for s in subs]
    assert len(keys) == len(set(keys)), "data-key 중복: %s" % keys
    secs = "\n    ".join(section(s["key"], s["name"], s["desc"], s["qs"], s.get("active", False))
                         for s in subs)
    tabs = "".join('<button type="button" role="tab" class="tab" data-key="%s">%s<span class="tcount">%d</span></button>'
                   % (s["key"], s["name"], len(s["qs"])) for s in subs)
    n_q = sum(len(s["qs"]) for s in subs)
    assert len(subs) == 7 and n_q == 140, (len(subs), n_q)

    html = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f5f3ef">
<title>동화중2 2차 예상문제 (2회) · 7과목</title>
<noscript><style>.subject{display:block!important}.subject .fb{display:block!important}</style></noscript>
<style>%s%s</style>
</head>
<body>
<header class="top">
  <div class="head-in">
    <h1>동화중 2학년 2학기 2차 예상문제 (2회)</h1>
    <p class="sub">국어 · 수학 · 도덕 · 과학 · 영어 · 생활중국어 · 역사 7과목 140문항 · 과목별 100점 만점 · 1회차와 다른 새 문항</p>
    <p class="notice">※ 2026학년도 2학기 2차 정기시험(12/14~16) 대비 <b>2회차</b> 예상문제 · 국어와 수학은 12/14(월), 나머지 5과목은 12/15(화)~12/16(수) 시험입니다 · 서술형은 빠져 있습니다</p>
    <p class="help">답을 고르면 이 기기에 자동 저장되고, 채점한 뒤 「📤 주디에게 결과 제출」을 누르면 과목별 100점 만점 점수와 틀린 문항이 주디에게 전달됩니다.</p>
  </div>
</header>
<div class="stickybar">
  <div class="stickybar-in">
    <nav class="tabs" id="tabs" role="tablist" aria-label="과목 선택">%s</nav>
    <div class="prog">
      <div class="bar"><i id="barFill"></i></div>
      <span id="progText"></span>
      <span id="progAll"></span>
    </div>
  </div>
</div>
<main class="wrap">
  <div id="summary"></div>
  <div id="list">
    %s
  </div>
</main>
<div class="actionbar">
  <div class="actionbar-in">
    <button type="button" class="btn" id="gradeBtn">채점하기</button>
    <button type="button" class="btn" id="revealBtn" aria-pressed="false">정답·해설 보기</button>
    <button type="button" class="btn" id="resetBtn" aria-label="이 과목 다시 풀기" title="이 과목 다시 풀기">↺</button>
  </div>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script>%s</script>
</body>
</html>
""" % (css, CSS_EXTRA, tabs, secs, js)

    out = os.path.join(HERE, "index.html")
    open(out, "w", encoding="utf-8").write(html)
    print("wrote", out, len(html), "bytes")


if __name__ == "__main__":
    main()
