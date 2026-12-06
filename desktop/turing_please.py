#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TURING, PLEASE  -  Departamento de Verificação Algorítmica
===========================================================
Um jogo 2D no estilo "Papers, Please" sobre Decidibilidade e Teoria da Computação.

Requisitos : Python 3.8+ e pygame  (pip install pygame)
Execução   : python turing_please.py

Controles
---------
  Mouse          : clicar nas abas do manual, nos carimbos e nos botões
  [1] ou [V]     : carimbo VERDE  -> DECIDÍVEL / PARA
  [2] ou [L]     : carimbo VERMELHO -> LOOP / INDECIDÍVEL
  [<-] [->]      : trocar a aba do Manual do Inspetor
  [ESPAÇO/ENTER] : avançar (relatório, telas finais)
  [M]            : liga/desliga o som      [ESC] : sair / voltar (2x durante o jogo)
  [F11]          : tela cheia (projetor)   [H]   : dica da ficha

MODO APRESENTAÇÃO ([P] na tela inicial): sem timer e sem demissão
  [A] / [D] ou clique : voto da plateia em PARA / LOOP     [S] : zera os votos
  [ESPAÇO]            : cronômetro de 10 s para a votação
  [PgUp] / [PgDn]     : volta / avança de ficha            [T] (menu) : sequência curta/completa

Toda a arte (mesa, fichas, autômatos, carimbos) é desenhada com pygame.draw e
todo o áudio é sintetizado em tempo de execução (sem numpy, sem arquivos
externos). Se o dispositivo de áudio não existir, o jogo roda em silêncio.
"""
import math
import random
import sys
from array import array

import pygame

# --------------------------------------------------------------------------
# Constantes gerais
# --------------------------------------------------------------------------
W, H = 1024, 768
FPS = 60
TURN_SECONDS = 600          # duração do turno (10 minutos)
INFRACTION_LIMIT = 3        # 3 infrações = demissão
HUD_H = 58

# Paleta retrô: sépia, cinza escuro, verde fósforo e vermelho carimbo
INK = (38, 30, 22)
PAPER = (224, 206, 160)
PAPER_LIGHT = (238, 224, 186)
PAPER_DARK = (190, 170, 122)
DESK = (58, 44, 34)
METAL = (74, 78, 74)
METAL_DARK = (46, 50, 46)
BLACK_CRT = (10, 18, 12)
PHOS = (96, 255, 130)
PHOS_DIM = (48, 140, 72)
AMBER = (240, 190, 80)
STAMP_RED = (190, 36, 36)
STAMP_GREEN = (36, 140, 64)
WOOD = (120, 80, 50)
WOOD_LIGHT = (150, 104, 66)
WHITE = (240, 240, 235)

# Geometria da interface
MANUAL = pygame.Rect(10, 66, 285, 692)
RIGHT = pygame.Rect(750, 66, 266, 692)
DOC_W, DOC_H = 410, 640
DOC_X, DOC_Y = 316, 76
MARK_C = (DOC_W // 2, 572)                 # centro da marca do carimbo no documento
G_RECT = pygame.Rect(760, 100, 246, 190)   # botão do carimbo verde
R_RECT = pygame.Rect(760, 300, 246, 190)   # botão do carimbo vermelho
FEED_BTN = pygame.Rect(DOC_X + 50, DOC_Y + DOC_H - 74, 310, 50)
START_BTN = pygame.Rect(212, 492, 290, 58)
PRES_BTN = pygame.Rect(522, 492, 290, 58)
HINT_RECT = pygame.Rect(DOC_X, 722, DOC_W, 40)       # post-it de dica sob a ficha
VOTE_RECT = pygame.Rect(760, 500, 246, 166)          # painel da plateia / combo
VOTE_G = pygame.Rect(770, 530, 226, 36)
VOTE_R = pygame.Rect(770, 572, 226, 36)
VOTE_T = pygame.Rect(770, 616, 226, 38)
PRES_SEQ_SHORT = [0, 3, 5, 6, 7]                     # fichas 1, 4, 6, 7 e 8
TAB_NAMES = ["DFAs", "Loops", "CFGs", "Turing"]
TAB_RECTS = [pygame.Rect(MANUAL.x + 14 + i * 64, MANUAL.y + 42, 62, 28) for i in range(4)]
MANUAL_TEXT = pygame.Rect(MANUAL.x + 16, MANUAL.y + 82, MANUAL.w - 32, MANUAL.h - 100)

LABEL_HALT = "DECIDÍVEL / PARA"
LABEL_LOOP = "LOOP / INDECIDÍVEL"

# --------------------------------------------------------------------------
# Utilidades: fontes, texto, matemática
# --------------------------------------------------------------------------
_FONT_CACHE = {}
FONT_NAMES = "couriernew,dejavusansmono,liberationmono,consolas,menlo,courier,monospace"


def F(size, bold=False):
    """Retorna (com cache) uma fonte monoespaçada do sistema."""
    key = (size, bold)
    if key not in _FONT_CACHE:
        try:
            font = pygame.font.SysFont(FONT_NAMES, size, bold=bold)
        except Exception:
            font = pygame.font.Font(None, size + 6)
        _FONT_CACHE[key] = font
    return _FONT_CACHE[key]


def text(surf, s, size, color, pos, bold=False, anchor="topleft", shadow=None):
    """Desenha uma linha de texto ancorada em `pos`. Retorna o Rect usado."""
    f = F(size, bold)
    img = f.render(s, True, color)
    r = img.get_rect(**{anchor: pos})
    if shadow:
        surf.blit(f.render(s, True, shadow), r.move(2, 2))
    surf.blit(img, r)
    return r


def wrap(s, font, width):
    """Quebra `s` em linhas que cabem em `width` pixels (respeita \\n)."""
    lines = []
    for para in s.split("\n"):
        cur = ""
        for word in para.split(" "):
            t = (cur + " " + word) if cur else word
            if font.size(t)[0] <= width:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(surf, s, size, color, rect, bold=False, gap=3):
    """Desenha texto com quebra de linha dentro de `rect`. Retorna o y final."""
    f = F(size, bold)
    y = rect.y
    for line in wrap(s, f, rect.w):
        if line:
            surf.blit(f.render(line, True, color), (rect.x, y))
        y += size + gap
    return y


def fit_size(lines, maxw, maxh, sizes, gap=6, bold=False):
    """Maior tamanho de fonte para o qual todas as linhas cabem."""
    for s in sizes:
        f = F(s, bold)
        if max(f.size(l)[0] for l in lines) <= maxw and len(lines) * (s + gap) <= maxh:
            return s
    return sizes[-1]


def layout_blocks(blocks, width, height, sizes=(19, 18, 17, 16, 15, 14, 13, 12, 11)):
    """Escolhe o maior tamanho de fonte em que todos os blocos cabem na área."""
    chosen = None
    for size in sizes:
        lay, total = [], 0
        for txt, color, bold, gap in blocks:
            lines = wrap(txt, F(size, bold), width)
            lay.append((lines, color, bold, gap))
            total += len(lines) * (size + 4) + gap
        chosen = (size, lay)
        if total <= height:
            break
    return chosen


def draw_blocks(surf, rect, blocks):
    size, lay = layout_blocks(blocks, rect.w, rect.h)
    y = rect.y
    for lines, color, bold, gap in lay:
        f = F(size, bold)
        for line in lines:
            if line:
                surf.blit(f.render(line, True, color), (rect.x, y))
            y += size + 4
        y += gap


def lerp(a, b, t):
    return a + (b - a) * t


def lerp2(p, q, t):
    return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def mmss(seconds):
    seconds = max(0, int(seconds))
    return "%02d:%02d" % (seconds // 60, seconds % 60)


# --------------------------------------------------------------------------
# Áudio sintetizado (sem numpy e sem arquivos). Falha silenciosamente.
# --------------------------------------------------------------------------
class Audio:
    def __init__(self):
        self.ok = False
        self.muted = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            info = pygame.mixer.get_init()
            if info and info[1] == -16:
                self.rate, _, self.ch = info
                self.ok = True
        except Exception:
            self.ok = False
        if self.ok:
            try:
                self._build()
            except Exception:
                self.ok = False

    # -- geradores ---------------------------------------------------------
    def _tone(self, freq, dur, vol=0.4, kind="sine", slide=0.0):
        n = max(1, int(self.rate * dur))
        out, ph = [], 0.0
        for i in range(n):
            t = i / n
            ph += (freq + slide * t) / self.rate
            if kind == "square":
                s = 1.0 if (ph % 1.0) < 0.5 else -1.0
            elif kind == "saw":
                s = 2 * (ph % 1.0) - 1
            elif kind == "noise":
                s = random.uniform(-1, 1)
            else:
                s = math.sin(2 * math.pi * ph)
            out.append(s * vol * (1 - t))
        return out

    @staticmethod
    def _mix(a, b):
        n = max(len(a), len(b))
        a = a + [0.0] * (n - len(a))
        b = b + [0.0] * (n - len(b))
        return [x + y for x, y in zip(a, b)]

    def _make(self, samples):
        buf = array("h")
        for s in samples:
            v = int(max(-1.0, min(1.0, s)) * 32000)
            for _ in range(self.ch):
                buf.append(v)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _build(self):
        T = self._tone
        self.sounds["click"] = self._make(T(900, 0.03, 0.25, "square"))
        self.sounds["paper"] = self._make(T(0, 0.16, 0.12, "noise"))
        self.sounds["stamp"] = self._make(
            self._mix(T(130, 0.24, 0.9, "sine", -80), T(0, 0.20, 0.35, "noise")))
        self.sounds["ok"] = self._make(T(660, 0.08, 0.35) + T(880, 0.14, 0.35))
        self.sounds["bad"] = self._make(T(150, 0.35, 0.4, "saw", -60))
        self.sounds["start"] = self._make(
            T(440, 0.08, 0.3, "square") + T(554, 0.08, 0.3, "square") + T(660, 0.16, 0.3, "square"))
        alarm = []
        for _ in range(3):
            alarm += T(880, 0.12, 0.3, "square") + T(620, 0.12, 0.3, "square")
        self.sounds["alarm"] = self._make(alarm)
        self.sounds["glitch"] = self._make(
            self._mix(T(0, 0.30, 0.35, "noise"), T(70, 0.30, 0.3, "square", 200)))
        self.sounds["tick"] = self._make(T(1200, 0.04, 0.2, "square"))
        self.sounds["cheer"] = self._make(
            T(523, 0.09, 0.3, "square") + T(659, 0.09, 0.3, "square")
            + T(784, 0.09, 0.3, "square") + T(1047, 0.28, 0.3, "square"))

    def play(self, name):
        if self.ok and not self.muted and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass


# --------------------------------------------------------------------------
# Primitivas de desenho para diagramas (autômatos) e carimbos
# --------------------------------------------------------------------------
def arrowhead(surf, tip, vec, size=9, color=INK):
    vx, vy = vec
    L = math.hypot(vx, vy) or 1.0
    vx, vy = vx / L, vy / L
    left = (tip[0] - vx * size - vy * size * 0.5, tip[1] - vy * size + vx * size * 0.5)
    right = (tip[0] - vx * size + vy * size * 0.5, tip[1] - vy * size - vx * size * 0.5)
    pygame.draw.polygon(surf, color, [tip, left, right])


def draw_state(surf, name, p, final, R=22):
    pygame.draw.circle(surf, PAPER_LIGHT, p, R)
    pygame.draw.circle(surf, INK, p, R, 2)
    if final:
        pygame.draw.circle(surf, INK, p, R - 5, 2)
    text(surf, name, 15, INK, p, True, "center")


def draw_edge(surf, pa, pb, label, bend, R=22):
    """Seta (reta ou curva de Bézier quadrática) entre dois estados."""
    ax, ay = pa
    bx, by = pb
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    cx = (ax + bx) / 2 + nx * bend * 2
    cy = (ay + by) / 2 + ny * bend * 2

    def unit(px, py, qx, qy):
        d = math.hypot(qx - px, qy - py) or 1.0
        return (qx - px) / d, (qy - py) / d

    sx, sy = unit(ax, ay, cx, cy)
    ex, ey = unit(bx, by, cx, cy)
    start = (ax + sx * R, ay + sy * R)
    end = (bx + ex * R, by + ey * R)
    pts = []
    for i in range(25):
        t = i / 24
        pts.append(((1 - t) ** 2 * start[0] + 2 * (1 - t) * t * cx + t * t * end[0],
                    (1 - t) ** 2 * start[1] + 2 * (1 - t) * t * cy + t * t * end[1]))
    pygame.draw.lines(surf, INK, False, pts, 2)
    arrowhead(surf, end, (end[0] - pts[-2][0], end[1] - pts[-2][1]))
    mid = (0.25 * start[0] + 0.5 * cx + 0.25 * end[0], 0.25 * start[1] + 0.5 * cy + 0.25 * end[1])
    s = 1 if bend > 0 else -1
    text(surf, label, 15, STAMP_RED, (mid[0] + nx * s * 12, mid[1] + ny * s * 12), True, "center")


def draw_loop(surf, p, label, d, R=22):
    """Laço (auto-transição). d = -1 desenha acima do estado, +1 abaixo."""
    x, y = p
    p0 = (x - R * 0.6, y + d * R * 0.8)
    p1 = (x - R * 1.5, y + d * R * 2.6)
    p2 = (x + R * 1.5, y + d * R * 2.6)
    p3 = (x + R * 0.6, y + d * R * 0.8)
    pts = []
    for i in range(25):
        t = i / 24
        a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1]))
    pygame.draw.lines(surf, INK, False, pts, 2)
    arrowhead(surf, p3, (pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]))
    text(surf, label, 15, STAMP_RED, (x, y + d * (R * 2.0 + 11)), True, "center")


def draw_dfa(surf, body, dfa):
    ox, oy = body.x, body.y
    pos = {n: (ox + v[0], oy + v[1]) for n, v in dfa["states"].items()}
    text(surf, dfa.get("caption", ""), 13, INK, (body.x + 8, body.y + 6), True)
    # seta de estado inicial
    sx, sy = pos[dfa["start"]]
    pygame.draw.line(surf, INK, (sx - 22 - 36, sy), (sx - 24, sy), 2)
    arrowhead(surf, (sx - 22, sy), (1, 0))
    for a, b, label, bend in dfa["edges"]:
        if a == b:
            draw_loop(surf, pos[a], label, bend)
        else:
            draw_edge(surf, pos[a], pos[b], label, bend)
    for n, v in dfa["states"].items():
        draw_state(surf, n, pos[n], v[2])
    # fita de entrada (se houver)
    if dfa.get("tape"):
        ty = body.y + 205
        text(surf, "Entrada w:", 15, INK, (body.x + 10, ty + 8), True)
        for i, ch in enumerate(dfa["tape"]):
            cell = pygame.Rect(body.x + 130 + i * 38, ty, 36, 34)
            pygame.draw.rect(surf, PAPER, cell)
            pygame.draw.rect(surf, INK, cell, 2)
            text(surf, ch, 20, INK, cell.center, True, "center")
    text(surf, "(círculo duplo = estado final; seta solta = inicial)", 12, INK,
         (body.x + 8, body.bottom - 20))


def draw_tool(surf, cx, bottom, color, w=170, lines=None):
    """Desenha um carimbo de borracha (base, pescoço e cabo de madeira)."""
    base = pygame.Rect(0, 0, w, 56)
    base.midbottom = (cx, bottom)
    neck = pygame.Rect(0, 0, 30, 34)
    neck.midbottom = (cx, base.top + 2)
    knob = pygame.Rect(0, 0, 76, 36)
    knob.midbottom = (cx, neck.top + 4)
    pygame.draw.rect(surf, (20, 16, 12), base.move(5, 5), border_radius=6)
    pygame.draw.rect(surf, WOOD, neck)
    pygame.draw.rect(surf, WOOD_LIGHT, knob, border_radius=16)
    pygame.draw.rect(surf, (70, 44, 26), knob, 2, border_radius=16)
    pygame.draw.rect(surf, color, base, border_radius=6)
    pygame.draw.rect(surf, (20, 20, 20), base, 3, border_radius=6)
    if lines:
        for i, ln in enumerate(lines):
            text(surf, ln, 14, WHITE, (base.centerx, base.y + 17 + i * 21), True, "center")


def make_mark(choice, rnd):
    """Marca de tinta que fica sobre o documento após o carimbo."""
    label, col = (LABEL_HALT, STAMP_GREEN) if choice == "halt" else (LABEL_LOOP, STAMP_RED)
    img = F(24, True).render(label, True, col)
    pad = 14
    s = pygame.Surface((img.get_width() + 2 * pad, img.get_height() + 2 * pad), pygame.SRCALPHA)
    s.blit(img, (pad, pad))
    pygame.draw.rect(s, col, s.get_rect(), 4, border_radius=6)
    pygame.draw.rect(s, col, s.get_rect().inflate(-12, -12), 1, border_radius=4)
    for _ in range(110):  # falhas de tinta
        s.set_at((rnd.randrange(s.get_width()), rnd.randrange(s.get_height())), (0, 0, 0, 0))
    s.set_alpha(228)
    return pygame.transform.rotate(s, rnd.uniform(-7, 7))


# --------------------------------------------------------------------------
# Dados: os 8 casos
# --------------------------------------------------------------------------
DFA_1 = {
    "caption": "DFA B  -  Alfabeto = {0,1}",
    "states": {"q0": (70, 120, False), "q1": (195, 120, False), "q2": (320, 120, True)},
    "start": "q0",
    "edges": [("q0", "q1", "1", 0), ("q1", "q2", "0", 0),
              ("q0", "q0", "0", -1), ("q1", "q1", "1", -1), ("q2", "q2", "0,1", -1)],
    "tape": "101",
}

DFA_3 = {
    "caption": "DFA B  -  Alfabeto = {0,1}",
    "states": {"q0": (100, 100, False), "q1": (280, 100, False),
               "q2": (100, 212, False), "q3": (280, 212, True)},
    "start": "q0",
    "edges": [("q0", "q1", "0", -24), ("q1", "q0", "0", -24),
              ("q0", "q0", "1", -1), ("q1", "q1", "1", -1),
              ("q2", "q3", "0,1", 0), ("q3", "q3", "0,1", 1)],
}

CASES = [
    {
        "id": 1, "ref": "A_DFA", "title": "Autômato Simples (A_DFA)", "kind": "dfa", "dfa": DFA_1,
        "question": "Este DFA aceita a cadeia 101?",
        "answer": "halt", "tab": 0,
        "expl": "Todo DFA lê a cadeia símbolo a símbolo e PARA após |w| passos: nunca entra em loop. "
                "Trace: q0 -1-> q1 -0-> q2 -1-> q2 (final), então aceita 101. "
                "A_DFA é DECIDÍVEL: basta simular o DFA sobre w.",
    },
    {
        "id": 2, "ref": "LOOP-01", "title": "Loop Simples", "kind": "code",
        "code": ["x = 1", "enquanto x > 0:", "    x = x + 1", "fim"],
        "question": "Este algoritmo termina?",
        "answer": "loop", "tab": 1,
        "expl": "x começa em 1 e só cresce, então x > 0 é sempre verdadeiro e o laço nunca termina. "
                "Este programa entra em LOOP infinito.",
    },
    {
        "id": 3, "ref": "E_DFA", "title": "Linguagem Vazia (E_DFA)", "kind": "dfa", "dfa": DFA_3,
        "question": "É possível decidir se a linguagem deste DFA é vazia?",
        "answer": "halt", "tab": 0,
        "expl": "E_DFA é DECIDÍVEL: marque os estados alcançáveis a partir do inicial (busca em grafo, "
                "que é finita). Aqui o único estado final, q3, é inalcançável, então L(B) é vazia. "
                "O algoritmo sempre para.",
    },
    {
        "id": 4, "ref": "LOOP-02", "title": "Busca Limitada", "kind": "code",
        "code": ["para i de 1 ate 1000:", "    se i == 999:", "        pare", "fim_para",
                 "imprima(\"fim\")"],
        "question": "Este código para em tempo finito?",
        "answer": "halt", "tab": 1,
        "expl": "O laço tem limite fixo de 1000 iterações e ainda por cima para em i = 999. "
                "Qualquer laço com limite superior constante termina: DECIDÍVEL / PARA.",
    },
    {
        "id": 5, "ref": "A_CFG", "title": "Gramática Livre de Contexto", "kind": "cfg",
        "cfg": ["G = ({S}, {a,b}, R, S)", "", "Regras R:", "   S -> a S b", "   S -> a b", "",
                "Cadeia: w = aabb"],
        "question": "É decidível se esta gramática gera aabb?",
        "answer": "halt", "tab": 2,
        "expl": "A_CFG é DECIDÍVEL: converta G para a forma normal de Chomsky e rode o algoritmo CYK "
                "(programação dinâmica), ou teste todas as derivações de até 2n-1 passos. "
                "Aqui: S -> aSb -> aabb. A gramática gera aabb.",
    },
    {
        "id": 6, "ref": "LOOP-03", "title": "Busca sem Limite Superior", "kind": "code",
        "code": ["// busca contraexemplo, sem limite", "n = 4", "enquanto verdadeiro:",
                 "    se n nao e soma de 2 primos:", "        pare", "    n = n + 2"],
        "question": "Este algoritmo termina? Existe garantia de parada em tempo finito?",
        "answer": "loop", "tab": 1,
        "expl": "Não há limite superior: o programa só para se existir um contraexemplo da conjectura "
                "de Goldbach (problema em aberto). Sem garantia de parada, trate como LOOP / "
                "INDECIDÍVEL. Em geral a parada é só semidecidível: simular revela o 'para', "
                "mas nunca o 'loop'.",
    },
    {
        "id": 7, "ref": "EQ_TM", "title": "Equivalência de TMs (EQ_TM)", "kind": "eqtm",
        "para": "Verifique se duas Máquinas de Turing arbitrárias M1 e M2 reconhecem exatamente a "
                "mesma linguagem.\n\nProposta do estagiário: rodar M1 e M2 em todas as cadeias, "
                "uma por uma, e comparar.",
        "question": "Existe um algoritmo que sempre decide isso (para qualquer par M1, M2)?",
        "answer": "loop", "tab": 3,
        "expl": "EQ_TM é INDECIDÍVEL. Se existisse um decisor para EQ_TM, bastaria comparar M com uma "
                "máquina que rejeita tudo para decidir E_TM, e por redução A_TM, que é indecidível. "
                "(Teorema de Rice: propriedades não triviais de L(M) são indecidíveis.) "
                "A proposta do estagiário nunca termina, pois há infinitas cadeias.",
    },
    {
        "id": 8, "ref": "A_TM / HALT", "title": "MÁQUINA D (A_TM)", "kind": "machine_d", "urgent": True,
        "para": "Este programa executa o Verificador Universal H sobre seu próprio código D. "
                "Se H disser que D para, D entra em loop infinito. "
                "Se H disser que D entra em loop, D para.",
        "code": ["D(<M>):", "  r = H(<M>, <M>)", "  se r == PARA:", "      loop_infinito()",
                 "  senao:  pare"],
        "question": "Carimbe o veredito: a MÁQUINA D (rodando sobre <D>) PARA ou ENTRA EM LOOP?",
        "answer": "paradox", "tab": 3,
        "expl": "",
    },
]

# Dica curta por ficha (tecla [H]); no modo clássico custa 20 créditos.
HINTS = {
    1: "Simule o DFA: 1 leva q0 a q1, 0 leva a q2, 1 mantém q2. Terminou em estado final?",
    2: "x só cresce a cada volta. A condição x > 0 chega a ficar falsa?",
    3: "Marque os estados alcançáveis a partir de q0. Algum deles é final?",
    4: "O laço tem limite fixo (1000 voltas). Isso garante que o programa termina?",
    5: "Existe algoritmo (CYK) que sempre termina em CFGs. Derive: S => aSb => aabb.",
    6: "Há limite superior? Algo garante que o 'pare' um dia acontece?",
    7: "Pense em redução a partir de A_TM e no Teorema de Rice.",
    8: "Suponha que H existe e rode D sobre <D>. Algum carimbo evita a contradição?",
}

MANUAL_TABS = [
    ("REGRAS DE DFAs", [
        "Um DFA lê a cadeia símbolo a símbolo, sem voltar atrás.",
        "Com |w| = n, ele faz exatamente n passos e PARA. Um DFA nunca entra em loop.",
        "A_DFA = {<B,w> | B aceita w} é DECIDÍVEL: simule B sobre w.",
        "E_DFA = {<B> | L(B) é vazia} é DECIDÍVEL: marque os estados alcançáveis a partir do "
        "inicial (busca em grafo). Se nenhum estado final foi marcado, a linguagem é vazia.",
        "Círculo duplo = estado final. Seta sem origem = estado inicial.",
    ]),
    ("REGRAS DE LOOPS", [
        "Se o número de iterações tem um limite constante, o programa PARA.",
        "Se a condição do laço nunca se torna falsa (ex.: x só cresce e o teste é x > 0), há LOOP.",
        "Sem limite superior e sem garantia de que o critério de parada ocorra, não há como "
        "saber: trate como LOOP / INDECIDÍVEL.",
        "Um 'se ... pare' dentro de um laço limitado não muda nada: o limite já garante o fim.",
    ]),
    ("REGRAS DE CFGs", [
        "A_CFG = {<G,w> | G gera w} é DECIDÍVEL.",
        "Algoritmo CYK: converta G para a forma normal de Chomsky e use programação "
        "dinâmica sobre as subcadeias de w. Tempo O(n^3 |G|).",
        "Alternativa: em FNC, toda derivação de w tem exatamente 2n-1 passos, "
        "então basta testar todas elas.",
        "Gerar aabb com S -> aSb | ab: S => aSb => aabb.",
    ]),
    ("TEOREMA DE TURING", [
        "A_TM = {<M,w> | M aceita w} é INDECIDÍVEL (Turing, 1936). O mesmo vale para o "
        "Problema da Parada.",
        "A_TM é reconhecível: simule M sobre w. Mas, se M entrar em loop, o simulador também.",
        "Redução: se A_TM se reduz a P, então P é indecidível. Ex.: E_TM, EQ_TM, REGULAR_TM.",
        "Teorema de Rice: toda propriedade não trivial da linguagem de uma TM é indecidível.",
        "A prova usa autorreferência (diagonalização): a máquina D.",
    ]),
]


# --------------------------------------------------------------------------
# Construção da ficha (documento de papel)
# --------------------------------------------------------------------------
def build_doc(case):
    rnd = random.Random(case["id"] * 77)
    s = pygame.Surface((DOC_W, DOC_H))
    s.fill(PAPER)
    for _ in range(320):                       # textura de papel
        x, y = rnd.randrange(DOC_W), rnd.randrange(DOC_H)
        c = rnd.choice([(212, 193, 146), (232, 216, 172), (205, 185, 138)])
        pygame.draw.rect(s, c, (x, y, 2, 2))
    pygame.draw.circle(s, (205, 180, 128), (rnd.randrange(260, 380), rnd.randrange(430, 520)), 26, 3)
    pygame.draw.rect(s, PAPER_DARK, s.get_rect(), 3)

    urgent = case.get("urgent", False)
    pygame.draw.rect(s, (150, 30, 30) if urgent else (62, 52, 42), (0, 0, DOC_W, 34))
    head = "!! FICHA URGENTE !!" if urgent else "DEPTO. DE VERIFICAÇÃO ALGORÍTMICA"
    text(s, head, 14, PAPER, (DOC_W // 2, 17), True, "center")
    text(s, "FICHA Nº %02d/08" % case["id"], 13, INK, (14, 44), True)
    text(s, "REF: " + case["ref"], 13, INK, (DOC_W - 14, 44), True, "topright")
    pygame.draw.line(s, INK, (14, 62), (DOC_W - 14, 62), 2)
    text(s, case["title"], 17, STAMP_RED if urgent else INK, (14, 70), True)

    body = pygame.Rect(14, 98, DOC_W - 28, 284)
    pygame.draw.rect(s, PAPER_LIGHT, body)
    pygame.draw.rect(s, INK, body, 2)
    kind = case["kind"]

    if kind == "dfa":
        draw_dfa(s, body, case["dfa"])

    elif kind in ("code", "machine_d"):
        code_rect = body.inflate(-16, -16)
        if kind == "machine_d":
            para_h = draw_wrapped(s, case["para"], 15, INK,
                                  pygame.Rect(body.x + 10, body.y + 10, body.w - 20, 120), gap=3)
            code_rect = pygame.Rect(body.x + 8, para_h + 6, body.w - 16, body.bottom - para_h - 14)
        pygame.draw.rect(s, BLACK_CRT, code_rect)
        pygame.draw.rect(s, PHOS_DIM, code_rect, 2)
        text(s, "PSEUDOCÓDIGO", 11, PHOS_DIM, (code_rect.x + 8, code_rect.y + 4))
        lines = case["code"]
        size = fit_size(["00 " + l for l in lines], code_rect.w - 20, code_rect.h - 30,
                        (20, 18, 16, 15, 14, 13, 12), gap=7)
        for i, ln in enumerate(lines):
            y = code_rect.y + 24 + i * (size + 7)
            text(s, "%02d" % (i + 1), size, PHOS_DIM, (code_rect.x + 8, y))
            color = PHOS_DIM if ln.strip().startswith("//") else PHOS
            text(s, ln, size, color, (code_rect.x + 8 + F(size).size("00 ")[0], y))

    elif kind == "cfg":
        pygame.draw.rect(s, BLACK_CRT, body.inflate(-16, -16))
        pygame.draw.rect(s, PHOS_DIM, body.inflate(-16, -16), 2)
        for i, ln in enumerate(case["cfg"]):
            text(s, ln, 20, PHOS, (body.x + 26, body.y + 28 + i * 31), True)

    elif kind == "eqtm":
        for i, name in enumerate(("M1", "M2")):
            box = pygame.Rect(body.x + 36 + i * 220, body.y + 14, 106, 64)
            pygame.draw.rect(s, PAPER, box)
            pygame.draw.rect(s, INK, box, 3)
            pygame.draw.rect(s, INK, box.inflate(-12, -12), 1)
            text(s, name, 24, INK, box.center, True, "center")
        text(s, "=?", 26, STAMP_RED, (body.centerx, body.y + 46), True, "center")
        text(s, "L(M1)  =?  L(M2)", 14, INK, (body.centerx, body.y + 92), True, "center")
        draw_wrapped(s, case["para"], 15, INK, pygame.Rect(body.x + 12, body.y + 116, body.w - 24, 160))

    # --- questão ---
    q = pygame.Rect(14, 394, DOC_W - 28, 110)
    pygame.draw.rect(s, INK, q, 2)
    text(s, "QUESTÃO:", 13, STAMP_RED, (q.x + 8, q.y + 6), True)
    draw_wrapped(s, case["question"], 15, INK, pygame.Rect(q.x + 8, q.y + 26, q.w - 16, q.h - 30))

    # --- área do parecer (tracejada) ---
    p = pygame.Rect(14, 516, DOC_W - 28, 112)
    for x in range(p.left, p.right, 10):
        pygame.draw.line(s, INK, (x, p.top), (min(x + 5, p.right), p.top), 1)
        pygame.draw.line(s, INK, (x, p.bottom), (min(x + 5, p.right), p.bottom), 1)
    for y in range(p.top, p.bottom, 10):
        pygame.draw.line(s, INK, (p.left, y), (p.left, min(y + 5, p.bottom)), 1)
        pygame.draw.line(s, INK, (p.right, y), (p.right, min(y + 5, p.bottom)), 1)
    text(s, "PARECER DO INSPETOR (carimbar aqui)", 11, PAPER_DARK, (p.centerx, p.y + 8), False, "midtop")
    return s


# --------------------------------------------------------------------------
# Superfícies estáticas pré-renderizadas
# --------------------------------------------------------------------------
def make_scanlines():
    s = pygame.Surface((W, H), pygame.SRCALPHA)
    for y in range(0, H, 3):
        pygame.draw.line(s, (0, 0, 0, 45), (0, y), (W, y))
    return s


def make_desk():
    rnd = random.Random(5)
    s = pygame.Surface((W, H))
    s.fill(DESK)
    for y in range(0, H, 4):                              # veios da madeira
        sh = rnd.randint(-7, 7)
        pygame.draw.line(s, (DESK[0] + sh, DESK[1] + sh, DESK[2] + sh), (0, y), (W, y), 2)
    mat = pygame.Rect(300, 62, 444, 702)                  # feltro da mesa
    pygame.draw.rect(s, (42, 64, 54), mat, border_radius=6)
    pygame.draw.rect(s, (24, 38, 32), mat, 4, border_radius=6)
    pygame.draw.rect(s, METAL, RIGHT, border_radius=8)    # painel dos carimbos
    pygame.draw.rect(s, METAL_DARK, RIGHT, 4, border_radius=8)
    for cx in (RIGHT.x + 14, RIGHT.right - 14):
        for cy in (RIGHT.y + 14, RIGHT.bottom - 14):
            pygame.draw.circle(s, (120, 124, 120), (cx, cy), 5)
            pygame.draw.circle(s, METAL_DARK, (cx, cy), 5, 1)
    return s


# --------------------------------------------------------------------------
# O jogo
# --------------------------------------------------------------------------
class Game:
    def __init__(self):
        self.audio = Audio()
        self.scan = make_scanlines()
        self.bg_desk = make_desk()
        self.state = "title"          # title | play | paradox | end | fired
        self.tab = 0
        self.t = 0.0                  # relógio global (animações)
        self.shake = 0.0
        self.fired_reason = ""
        self.page = 0
        self.manual_cache = {}
        self.mode = "classic"         # classic | present
        self.pres_full = False        # apresentação: False = sequência curta
        self.reset()

    # -- ciclo de vida --------------------------------------------------------
    def reset(self):
        if self.mode == "present" and not self.pres_full:
            self.order = list(PRES_SEQ_SHORT)
        else:
            self.order = list(range(len(CASES)))
        self.pos = 0
        self.idx = self.order[0]
        self.score = 0
        self.infractions = 0
        self.time_left = float(TURN_SECONDS)
        self.time_used = 0.0
        self.results = [None] * len(CASES)      # True / False / "paradox" / None
        self.phase = "slidein"
        self.pt = 0.0
        self.doc = None
        self.marked = False
        self.choice = None
        self.last_correct = None
        self.sub_t = 0.0
        self.glitch_tick = 0.0
        self.page = 0
        self.combo = 0
        self.best_combo = 0
        self.aud_score = 0
        self.votes = {"halt": 0, "loop": 0}
        self.vote_timer = 0.0
        self.show_hint = False
        self.hints_used = set()
        self.aud_msg = ""
        self.bonus_msg = ""
        self.esc_warn = 0.0
        self.particles = []

    def new_game(self, mode=None):
        if mode:
            self.mode = mode
        self.reset()
        self.state = "play"
        self.audio.play("start")
        self.start_case()

    def start_case(self):
        case = CASES[self.idx]
        self.doc = build_doc(case)
        self.phase, self.pt = "slidein", 0.0
        self.marked = False
        self.choice = None
        self.tab = case["tab"]
        self.votes = {"halt": 0, "loop": 0}
        self.vote_timer = 0.0
        self.show_hint = False
        self.aud_msg = ""
        self.bonus_msg = ""
        self.audio.play("alarm" if case.get("urgent") else "paper")

    def go_fired(self, reason):
        self.fired_reason = reason
        self.state = "fired"
        self.audio.play("bad")

    def advance(self):
        """Sai da tela de relatório e traz a próxima ficha (ou demite)."""
        if self.mode == "classic" and self.infractions >= INFRACTION_LIMIT:
            self.go_fired("Você acumulou %d infrações. O Departamento agradece os serviços prestados." % INFRACTION_LIMIT)
            return
        if self.pos + 1 >= len(self.order):
            self.state = "end"
            self.page = 0
            return
        self.pos += 1
        self.idx = self.order[self.pos]
        self.start_case()

    def goto(self, delta):
        """Modo apresentação: pula para a ficha anterior/seguinte sem carimbar."""
        if self.mode != "present" or self.state != "play" or self.phase not in ("idle", "feedback"):
            return
        npos = self.pos + delta
        if 0 <= npos < len(self.order):
            self.pos = npos
            self.idx = self.order[npos]
            self.start_case()

    def toggle_hint(self):
        if self.state != "play" or self.phase not in ("slidein", "idle"):
            return
        self.show_hint = not self.show_hint
        if self.show_hint and self.mode == "classic" and self.idx not in self.hints_used:
            self.hints_used.add(self.idx)
            self.score -= 20
        self.audio.play("click")

    def add_vote(self, choice):
        if self.mode == "present" and self.state == "play" and self.phase in ("slidein", "idle"):
            self.votes[choice] += 1
            self.audio.play("tick")

    def start_vote(self):
        if self.mode == "present" and self.phase == "idle":
            self.vote_timer = 0.0 if self.vote_timer > 0 else 10.0
            self.audio.play("click")

    def confetti(self, x, y, n=80):
        cols = [(255, 90, 90), (255, 210, 80), (96, 255, 130), (110, 190, 255),
                (255, 140, 230), (240, 240, 235)]
        for _ in range(n):
            a = random.uniform(-math.pi, 0)
            sp = random.uniform(180, 620)
            self.particles.append([x, y, math.cos(a) * sp, math.sin(a) * sp,
                                   random.uniform(1.4, 2.6), random.choice(cols), random.randint(4, 9)])

    # -- carimbo ----------------------------------------------------------------
    def stamp(self, choice):
        if self.state != "play" or self.phase != "idle":
            return
        self.choice = choice
        self.phase, self.pt = "stamp", 0.0
        self.marked = False
        self.audio.play("click")
        src = G_RECT if choice == "halt" else R_RECT
        self.stamp_start = (src.centerx, src.bottom - 52)
        self.stamp_end = (DOC_X + MARK_C[0], DOC_Y + MARK_C[1] + 34)

    def stamp_pos(self):
        t, s, e = self.pt, self.stamp_start, self.stamp_end
        up = (e[0], e[1] - 26)
        if t < 0.28:
            return lerp2(s, up, ease(t / 0.28))
        if t < 0.34:
            return lerp2(up, e, (t - 0.28) / 0.06)
        if t < 0.50:
            return e
        if t < 0.90:
            return lerp2(e, s, ease((t - 0.5) / 0.4))
        return s

    def apply_mark(self):
        """Deixa a marca de tinta no documento e avalia a decisão do jogador."""
        self.marked = True
        rnd = random.Random()
        mark = make_mark(self.choice, rnd)
        self.doc.blit(mark, mark.get_rect(center=(MARK_C[0] + rnd.randint(-8, 8), MARK_C[1] + rnd.randint(-5, 5))))
        self.audio.play("stamp")
        self.shake = 0.18
        self.vote_timer = 0.0
        case = CASES[self.idx]
        if case["answer"] == "paradox":
            self.results[self.idx] = "paradox"
            return
        replay = self.results[self.idx] is not None      # ficha revisitada (modo apresentação)
        correct = (self.choice == case["answer"])
        self.results[self.idx] = correct
        self.last_correct = correct
        self.bonus_msg = ""
        self.aud_msg = ""
        if self.mode == "present":
            v = self.votes
            if v["halt"] + v["loop"] > 0 and v["halt"] != v["loop"]:
                maj = "halt" if v["halt"] > v["loop"] else "loop"
                if maj == case["answer"]:
                    self.aud_msg = "ok"
                    if not replay:
                        self.aud_score += 1
                else:
                    self.aud_msg = "bad"
        if correct:
            self.combo += 1
            self.best_combo = max(self.best_combo, self.combo)
            gain = 100
            if self.mode == "classic" and self.combo >= 2:
                bonus = min(100, 25 * (self.combo - 1))
                gain += bonus
                self.bonus_msg = "COMBO x%d  (+%d de bônus)" % (self.combo, bonus)
            if not replay:
                self.score += gain
            self.audio.play("ok")
            self.confetti(DOC_X + MARK_C[0], DOC_Y + MARK_C[1], 90)
            if self.aud_msg == "ok":
                self.audio.play("cheer")
                self.confetti(DOC_X + DOC_W // 2, DOC_Y + 120, 60)
        else:
            self.combo = 0
            if self.mode == "classic":
                self.score -= 50
                self.infractions += 1
            self.audio.play("bad")
            self.shake = 0.35

    # -- eventos ----------------------------------------------------------------
    def handle_event(self, e):
        st = self.state
        if e.type == pygame.KEYDOWN:
            k = e.key
            if k == pygame.K_m:
                self.audio.muted = not self.audio.muted
                return None
            if k == pygame.K_F11:
                try:
                    pygame.display.toggle_fullscreen()
                except Exception:
                    pass
                return None
            confirm = k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
            if st == "title":
                if confirm:
                    self.new_game("classic")
                elif k == pygame.K_p:
                    self.new_game("present")
                elif k == pygame.K_t:
                    self.pres_full = not self.pres_full
                    self.audio.play("click")
                elif k == pygame.K_ESCAPE:
                    return "quit"
            elif st == "play":
                if k == pygame.K_ESCAPE:
                    # exige duas pressões seguidas: evita perder a apresentação por acidente
                    if self.esc_warn > 0:
                        self.esc_warn = 0.0
                        self.state = "title"
                    else:
                        self.esc_warn = 2.0
                elif k == pygame.K_LEFT:
                    self.tab = (self.tab - 1) % 4
                elif k == pygame.K_RIGHT:
                    self.tab = (self.tab + 1) % 4
                elif k == pygame.K_h:
                    self.toggle_hint()
                elif k == pygame.K_PAGEDOWN:
                    self.goto(1)
                elif k == pygame.K_PAGEUP:
                    self.goto(-1)
                elif self.mode == "present" and k == pygame.K_a:
                    self.add_vote("halt")
                elif self.mode == "present" and k == pygame.K_d:
                    self.add_vote("loop")
                elif self.mode == "present" and k == pygame.K_s:
                    self.votes = {"halt": 0, "loop": 0}
                    self.audio.play("click")
                elif self.mode == "present" and self.phase == "idle" and confirm:
                    self.start_vote()
                elif self.phase == "idle":
                    if k in (pygame.K_1, pygame.K_KP1, pygame.K_v):
                        self.stamp("halt")
                    elif k in (pygame.K_2, pygame.K_KP2, pygame.K_l):
                        self.stamp("loop")
                elif self.phase == "feedback" and confirm:
                    self.advance()
            elif st == "end":
                if k == pygame.K_ESCAPE:
                    return "quit"
                if k == pygame.K_LEFT:
                    self.page = max(0, self.page - 1)
                elif confirm or k == pygame.K_RIGHT:
                    if self.page < 2:
                        self.page += 1
                        self.audio.play("click")
                    elif confirm:
                        self.new_game()
                elif k == pygame.K_r:
                    self.new_game()
            elif st == "fired":
                if k == pygame.K_ESCAPE:
                    return "quit"
                if confirm or k == pygame.K_r:
                    self.new_game()
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            pos = e.pos
            if st == "title":
                if START_BTN.collidepoint(pos):
                    self.new_game("classic")
                elif PRES_BTN.collidepoint(pos):
                    self.new_game("present")
            elif st == "play":
                for i, r in enumerate(TAB_RECTS):
                    if r.collidepoint(pos):
                        self.tab = i
                        self.audio.play("click")
                if self.mode == "present":
                    if VOTE_G.collidepoint(pos):
                        self.add_vote("halt")
                    elif VOTE_R.collidepoint(pos):
                        self.add_vote("loop")
                    elif VOTE_T.collidepoint(pos):
                        self.start_vote()
                if self.phase == "idle":
                    if G_RECT.collidepoint(pos):
                        self.stamp("halt")
                    elif R_RECT.collidepoint(pos):
                        self.stamp("loop")
                elif self.phase == "feedback" and FEED_BTN.collidepoint(pos):
                    self.advance()
            elif st == "end":
                if self.page < 2:
                    self.page += 1
                    self.audio.play("click")
                else:
                    self.new_game()
            elif st == "fired":
                self.new_game()
        return None

    # -- atualização ----------------------------------------------------------------
    def update(self, dt):
        self.t += dt
        self.shake = max(0.0, self.shake - dt)
        self.esc_warn = max(0.0, self.esc_warn - dt)
        if self.particles:
            for p in self.particles:
                p[4] -= dt
                p[2] *= (1 - 0.6 * dt)
                p[3] += 900 * dt
                p[0] += p[2] * dt
                p[1] += p[3] * dt
            self.particles = [p for p in self.particles if p[4] > 0 and p[1] < H + 20]
        if self.vote_timer > 0 and self.state == "play" and self.phase == "idle":
            before = math.ceil(self.vote_timer)
            self.vote_timer -= dt
            if self.vote_timer <= 0:
                self.vote_timer = 0.0
                self.audio.play("start")
            elif math.ceil(self.vote_timer) != before:
                self.audio.play("tick")
        if self.state == "play":
            self.update_play(dt)
        elif self.state == "paradox":
            self.sub_t += dt
            self.glitch_tick -= dt
            if self.glitch_tick <= 0:
                self.audio.play("glitch")
                self.glitch_tick = 0.55
            if self.sub_t >= 7.5:
                self.state = "end"
                self.page = 0

    def update_play(self, dt):
        self.pt += dt
        if self.phase != "feedback" and self.mode == "classic":
            self.time_left -= dt
            self.time_used += dt
            if self.time_left <= 0:
                self.time_left = 0
                self.go_fired("TEMPO ESGOTADO: o turno terminou antes de você concluir as fichas.")
                return
        if self.phase == "slidein":
            if self.pt >= 0.5:
                self.phase, self.pt = "idle", 0.0
        elif self.phase == "stamp":
            if not self.marked and self.pt >= 0.34:
                self.apply_mark()
            if self.pt >= 0.95:
                if CASES[self.idx]["answer"] == "paradox":
                    self.state = "paradox"
                    self.sub_t = 0.0
                    self.glitch_tick = 0.0
                    self.audio.play("alarm")
                else:
                    self.phase, self.pt = "slideout", 0.0
                    self.audio.play("paper")
        elif self.phase == "slideout":
            if self.pt >= 0.6:
                self.phase, self.pt = "feedback", 0.0

    # -- desenho: jogo ----------------------------------------------------------------
    def draw(self, c):
        st = self.state
        if st == "title":
            self.draw_title(c)
        elif st in ("play", "paradox"):
            self.draw_play(c)
        elif st == "end":
            self.draw_end(c)
        elif st == "fired":
            self.draw_fired(c)

    def present(self, screen, canvas):
        """Copia o canvas para a tela, com tremor e efeito de glitch quando preciso."""
        if self.state == "paradox":
            self.present_glitch(screen, canvas)
            return
        if self.shake > 0:
            amp = int(2 + self.shake * 14)
            screen.fill((0, 0, 0))
            screen.blit(canvas, (random.randint(-amp, amp), random.randint(-amp, amp)))
        else:
            screen.blit(canvas, (0, 0))

    def present_glitch(self, screen, canvas):
        t = self.sub_t
        k = min(1.0, t / 3.0)
        screen.fill((0, 0, 0))
        red = canvas.copy()
        red.fill((255, 0, 0), special_flags=pygame.BLEND_RGB_MULT)
        cyan = canvas.copy()
        cyan.fill((0, 255, 255), special_flags=pygame.BLEND_RGB_MULT)
        off = int(4 + 12 * k)
        screen.blit(red, (-off, 0))
        screen.blit(cyan, (off, 0), special_flags=pygame.BLEND_RGB_ADD)
        for _ in range(int(6 + 26 * k)):                       # fatias deslocadas
            y = random.randrange(H - 8)
            h = min(random.randrange(4, int(12 + 50 * k)), H - y)
            dx = random.randint(-int(20 + 170 * k), int(20 + 170 * k))
            screen.blit(canvas, (dx, y), pygame.Rect(0, y, W, h))
        for _ in range(int(3 + 12 * k)):                       # barras de ruído
            col = random.choice([(255, 0, 60), (0, 255, 120), (255, 255, 255), (15, 15, 15)])
            pygame.draw.rect(screen, col, (random.randrange(W), random.randrange(H),
                                           random.randrange(20, 320), random.choice([2, 3, 4, 8])))
        screen.blit(self.scan, (0, 0))
        # faixa de alerta
        ov = pygame.Surface((W, 210), pygame.SRCALPHA)
        ov.fill((120, 0, 0, 175))
        screen.blit(ov, (0, 280))
        flash = int(t * 6) % 2 == 0
        col = (255, 240, 240) if flash else (255, 90, 90)
        text(screen, "PARADOXO LÓGICO DETECTADO", 44, col, (W // 2 + random.randint(-3, 3), 328),
             True, "center", shadow=(0, 0, 0))
        text(screen, "-- CONTRADIÇÃO DE TURING --", 26, AMBER, (W // 2, 376), True, "center", shadow=(0, 0, 0))
        msgs = ["H(D) = PARA   ->  D entra em loop   (H errou)",
                "H(D) = LOOP   ->  D para            (H errou)",
                "CONCLUSÃO: o verificador universal H não pode existir."]
        for i, m in enumerate(msgs):
            if t > 1.2 + i * 1.0:
                text(screen, m, 19, WHITE, (W // 2, 418 + i * 25), True, "center", shadow=(0, 0, 0))
        if t > 6.2:                                            # apagão final
            for _ in range(5):
                pygame.draw.rect(screen, (0, 0, 0), (0, random.randrange(H), W, random.randrange(20, 140)))

    def draw_play(self, c):
        c.blit(self.bg_desk, (0, 0))
        self.draw_manual(c)
        self.draw_right(c)
        if self.phase == "feedback":
            self.draw_feedback(c)
        else:
            self.draw_document(c)
            self.draw_hint(c)
        self.draw_stamp_in_flight(c)
        self.draw_hud(c)
        if self.esc_warn > 0:
            r = pygame.Rect(W // 2 - 240, 8, 480, 42)
            pygame.draw.rect(c, (120, 24, 24), r, border_radius=6)
            pygame.draw.rect(c, (255, 120, 104), r, 2, border_radius=6)
            text(c, "Pressione ESC de novo para voltar ao menu", 16, WHITE, r.center, True, "center")
        for p in self.particles:                       # confete
            pygame.draw.rect(c, p[5], (int(p[0]), int(p[1]), p[6], p[6] // 2 + 2))

    def draw_hint(self, c):
        if not (self.show_hint and self.phase in ("slidein", "idle")):
            return
        r = HINT_RECT
        pygame.draw.rect(c, (20, 30, 24), r.move(4, 4))
        pygame.draw.rect(c, (250, 230, 120), r)
        pygame.draw.rect(c, (150, 120, 40), r, 2)
        draw_wrapped(c, "DICA: " + HINTS[CASES[self.idx]["id"]], 13, INK,
                     pygame.Rect(r.x + 8, r.y + 4, r.w - 16, r.h - 6), bold=True, gap=2)

    def draw_hud(self, c):
        pres = self.mode == "present"
        pygame.draw.rect(c, (20, 22, 20), (0, 0, W, HUD_H))
        pygame.draw.line(c, PHOS_DIM, (0, HUD_H), (W, HUD_H), 3)
        text(c, "MODO APRESENTAÇÃO" if pres else "DIA 01 - TURNO A", 17,
             AMBER if pres else PHOS, (16, 18), True)
        text(c, "FICHA %d/%d" % (self.pos + 1, len(self.order)), 17, PHOS, (232, 18), True)
        if pres:
            text(c, "SEM TIMER", 17, PHOS_DIM, (376, 18), True)
        else:
            low = self.time_left < 60
            tcol = (255, 80, 70) if (low and int(self.t * 2) % 2 == 0) else (AMBER if low else PHOS)
            text(c, "TEMPO " + mmss(self.time_left), 20, tcol, (376, 16), True)
        text(c, "CRÉDITOS %5d" % self.score, 17, PHOS, (540, 18), True)
        if pres:
            text(c, "PLATEIA %d PTS" % self.aud_score, 17, AMBER, (738, 18), True)
        else:
            text(c, "INFRAÇÕES", 17, PHOS, (738, 18), True)
            for i in range(INFRACTION_LIMIT):
                r = pygame.Rect(868 + i * 40, 14, 32, 30)
                pygame.draw.rect(c, (60, 20, 20) if i < self.infractions else (20, 40, 26), r)
                pygame.draw.rect(c, STAMP_RED if i < self.infractions else PHOS_DIM, r, 2)
                if i < self.infractions:
                    text(c, "X", 22, (255, 90, 80), r.center, True, "center")

    def draw_manual(self, c):
        pygame.draw.rect(c, (24, 12, 10), MANUAL.move(6, 6), border_radius=8)
        pygame.draw.rect(c, (96, 36, 30), MANUAL, border_radius=8)
        pygame.draw.rect(c, (58, 22, 18), MANUAL, 3, border_radius=8)
        inner = MANUAL.inflate(-20, -20)
        pygame.draw.rect(c, PAPER, inner)
        pygame.draw.line(c, PAPER_DARK, (inner.x, inner.y + 66), (inner.right, inner.y + 66), 2)
        text(c, "MANUAL DO INSPETOR", 16, INK, (MANUAL.centerx, MANUAL.y + 24), True, "center")
        mx, my = pygame.mouse.get_pos()
        for i, r in enumerate(TAB_RECTS):
            active = (i == self.tab)
            col = PAPER_LIGHT if active else (170, 150, 108)
            if not active and r.collidepoint(mx, my):
                col = (196, 176, 130)
            pygame.draw.rect(c, col, r, border_top_left_radius=6, border_top_right_radius=6)
            pygame.draw.rect(c, INK, r, 2, border_top_left_radius=6, border_top_right_radius=6)
            text(c, TAB_NAMES[i], 13, INK, r.center, active, "center")
        title, items = MANUAL_TABS[self.tab]
        text(c, title, 15, STAMP_RED, (MANUAL_TEXT.x, MANUAL_TEXT.y - 4), True)
        area = pygame.Rect(MANUAL_TEXT.x, MANUAL_TEXT.y + 24, MANUAL_TEXT.w, MANUAL_TEXT.h - 24)
        blocks = [("* " + it, INK, False, 8) for it in items]
        draw_blocks(c, area, blocks)

    def draw_right(self, c):
        text(c, "CARIMBOS", 18, WHITE, (RIGHT.centerx, RIGHT.y + 22), True, "center")
        mx, my = pygame.mouse.get_pos()
        stamping = (self.phase == "stamp" and self.pt < 0.9)
        for choice, rect, color, lines, key in (
                ("halt", G_RECT, STAMP_GREEN, ["DECIDÍVEL", "PARA"], "1"),
                ("loop", R_RECT, STAMP_RED, ["LOOP", "INDECIDÍVEL"], "2")):
            hover = rect.collidepoint(mx, my) and self.phase == "idle" and self.state == "play"
            pygame.draw.rect(c, (58, 62, 58) if not hover else (86, 92, 86), rect, border_radius=8)
            pygame.draw.rect(c, METAL_DARK, rect, 3, border_radius=8)
            pad = pygame.Rect(rect.x + 22, rect.bottom - 44, rect.w - 44, 26)
            pygame.draw.rect(c, tuple(int(v * 0.45) for v in color), pad, border_radius=4)
            pygame.draw.rect(c, (16, 16, 16), pad, 2, border_radius=4)
            text(c, "[%s]" % key, 15, AMBER, (rect.x + 12, rect.y + 8), True)
            if not (stamping and self.choice == choice):
                draw_tool(c, rect.centerx, rect.bottom - 52, color, 170, lines)
        self.draw_vote_panel(c, mx, my)
        text(c, "Clique nos carimbos ou", 13, WHITE, (RIGHT.centerx, 682), False, "center")
        text(c, "use as teclas [1] e [2]", 13, WHITE, (RIGHT.centerx, 698), False, "center")
        text(c, "[H] dica  [M] som  [F11] tela", 12, PAPER_DARK, (RIGHT.centerx, 718), False, "center")
        text(c, "[PgUp][PgDn] muda a ficha" if self.mode == "present" else "[ESC][ESC] volta ao menu",
             12, PAPER_DARK, (RIGHT.centerx, 736), False, "center")

    def draw_vote_panel(self, c, mx, my):
        """Modo apresentação: votação da plateia. Modo clássico: contador de combo."""
        r = VOTE_RECT
        pygame.draw.rect(c, METAL_DARK, r, border_radius=8)
        pygame.draw.rect(c, (20, 22, 20), r, 3, border_radius=8)
        if self.mode != "present":
            text(c, "SEQUÊNCIA DE ACERTOS", 14, AMBER, (r.centerx, r.y + 22), True, "center")
            text(c, "COMBO x%d" % self.combo, 30, PHOS if self.combo else PHOS_DIM,
                 (r.centerx, r.y + 70), True, "center")
            text(c, "melhor: x%d" % self.best_combo, 14, PHOS_DIM, (r.centerx, r.y + 106), False, "center")
            text(c, "acertos seguidos dão bônus", 12, WHITE, (r.centerx, r.y + 136), False, "center")
            return
        text(c, "PLATEIA - VOTOS", 14, AMBER, (r.centerx, r.y + 8), True, "midtop")
        v = self.votes
        tot = max(1, v["halt"] + v["loop"])
        for rect, key, col, lab, kk in ((VOTE_G, "halt", STAMP_GREEN, "PARA", "A"),
                                        (VOTE_R, "loop", STAMP_RED, "LOOP", "D")):
            hover = rect.collidepoint(mx, my)
            pygame.draw.rect(c, (20, 24, 20), rect, border_radius=5)
            w = int((rect.w - 4) * v[key] / tot)
            if w > 0:
                pygame.draw.rect(c, col, (rect.x + 2, rect.y + 2, w, rect.h - 4), border_radius=4)
            pygame.draw.rect(c, WHITE if hover else (16, 16, 16), rect, 2, border_radius=5)
            text(c, "[%s] %s" % (kk, lab), 15, WHITE, (rect.x + 10, rect.centery), True, "midleft", shadow=(0, 0, 0))
            text(c, str(v[key]), 20, WHITE, (rect.right - 10, rect.centery), True, "midright", shadow=(0, 0, 0))
        running = self.vote_timer > 0
        hot = running and self.vote_timer <= 3 and int(self.t * 4) % 2 == 0
        pygame.draw.rect(c, (160, 40, 30) if hot else ((120, 70, 20) if running else (50, 54, 50)),
                         VOTE_T, border_radius=6)
        pygame.draw.rect(c, (16, 16, 16), VOTE_T, 2, border_radius=6)
        label = "VOTEM!  %ds" % math.ceil(self.vote_timer) if running else "[ESPAÇO] cronômetro 10s"
        text(c, label, 18 if running else 14, WHITE, VOTE_T.center, True, "center")

    def draw_stamp_in_flight(self, c):
        if self.state in ("play", "paradox") and self.phase == "stamp" and self.pt < 0.9:
            pos = self.stamp_pos()
            color, lines = ((STAMP_GREEN, ["DECIDÍVEL", "PARA"]) if self.choice == "halt"
                            else (STAMP_RED, ["LOOP", "INDECIDÍVEL"]))
            draw_tool(c, int(pos[0]), int(pos[1]), color, 170, lines)

    def doc_offset(self):
        if self.phase == "slidein":
            return -(DOC_H + DOC_Y) * (1 - ease(self.pt / 0.5))
        if self.phase == "slideout":
            return ease(self.pt / 0.6) * (H - DOC_Y + 20)
        return 0

    def draw_document(self, c):
        off = int(self.doc_offset())
        r = pygame.Rect(DOC_X, DOC_Y + off, DOC_W, DOC_H)
        pygame.draw.rect(c, (20, 30, 24), r.move(7, 8))
        c.blit(self.doc, r.topleft)
        if CASES[self.idx].get("urgent") and self.phase in ("slidein", "idle"):
            g = int(70 + 70 * math.sin(self.t * 8))
            pygame.draw.rect(c, (255, g, 60), r.inflate(10, 10), 4)

    def draw_feedback(self, c):
        case = CASES[self.idx]
        r = pygame.Rect(DOC_X, DOC_Y, DOC_W, DOC_H)
        pygame.draw.rect(c, (20, 30, 24), r.move(7, 8), border_radius=10)
        pygame.draw.rect(c, BLACK_CRT, r, border_radius=10)
        pygame.draw.rect(c, PHOS_DIM, r, 3, border_radius=10)
        text(c, "RELATÓRIO - FICHA %02d/08" % case["id"], 16, PHOS, (r.centerx, r.y + 28), True, "center")
        if self.last_correct:
            text(c, "[ OK ] PARECER CORRETO  +100", 18, PHOS, (r.centerx, r.y + 66), True, "center")
        elif self.mode == "classic":
            text(c, "[ ERRO ] INFRAÇÃO  -50", 18, (255, 96, 84), (r.centerx, r.y + 66), True, "center")
        else:
            text(c, "[ ERRO ] PARECER INCORRETO", 18, (255, 96, 84), (r.centerx, r.y + 66), True, "center")
        ans = LABEL_HALT if case["answer"] == "halt" else LABEL_LOOP
        text(c, "Veredito correto: " + ans, 15, AMBER, (r.centerx, r.y + 92), False, "center")
        extra, ecol = "", AMBER
        if self.mode == "present":
            v = self.votes
            if v["halt"] + v["loop"] > 0:
                extra = "Plateia: PARA %d x LOOP %d - " % (v["halt"], v["loop"])
                if self.aud_msg == "ok":
                    extra += "a maioria ACERTOU!"
                    ecol = PHOS
                elif self.aud_msg == "bad":
                    extra += "a maioria errou."
                    ecol = (255, 120, 104)
                else:
                    extra += "empate."
        elif self.bonus_msg:
            extra = self.bonus_msg
        if extra:
            text(c, extra, 13, ecol, (r.centerx, r.y + 114), True, "center")
        pygame.draw.line(c, PHOS_DIM, (r.x + 20, r.y + 132), (r.right - 20, r.y + 132), 1)
        area = pygame.Rect(r.x + 20, r.y + 142, r.w - 40, r.h - 142 - 96)
        draw_blocks(c, area, [(case["expl"], PHOS, False, 0)])
        mx, my = pygame.mouse.get_pos()
        hot = FEED_BTN.collidepoint(mx, my)
        pygame.draw.rect(c, (30, 80, 46) if hot else (20, 54, 32), FEED_BTN, border_radius=6)
        pygame.draw.rect(c, PHOS, FEED_BTN, 2, border_radius=6)
        label = ("ENCERRAR TURNO [ESPAÇO]"
                 if self.mode == "classic" and self.infractions >= INFRACTION_LIMIT
                 else "PRÓXIMA FICHA [ESPAÇO]")
        text(c, label, 17, PHOS, FEED_BTN.center, True, "center")
        c.blit(self.scan, (0, 0), pygame.Rect(r))

    # -- desenho: tela inicial ----------------------------------------------------------------
    def draw_title(self, c):
        c.blit(self.bg_desk, (0, 0))
        panel = pygame.Rect(120, 50, W - 240, 640)
        pygame.draw.rect(c, BLACK_CRT, panel, border_radius=18)
        pygame.draw.rect(c, PHOS_DIM, panel, 4, border_radius=18)
        for dx, dy, col in ((3, 3, PHOS_DIM), (-1, -1, (30, 90, 50))):       # brilho do fósforo
            text(c, "TURING, PLEASE", 72, col, (W // 2 + dx, 138 + dy), True, "center")
        text(c, "TURING, PLEASE", 72, PHOS, (W // 2, 138), True, "center")
        text(c, "DEPARTAMENTO DE VERIFICAÇÃO ALGORÍTMICA", 22, AMBER, (W // 2, 205), True, "center")
        pygame.draw.line(c, PHOS_DIM, (180, 236), (W - 180, 236), 2)
        intro = [
            "Bem-vindo, Inspetor. Fichas com algoritmos, autômatos e problemas de decisão",
            "chegarão à sua mesa. Para cada uma, consulte o Manual e decida:",
            "",
            "   [1] carimbo VERDE   -> DECIDÍVEL / PARA",
            "   [2] carimbo VERMELHO -> LOOP / INDECIDÍVEL",
            "",
            "Acertos rendem créditos. 3 infrações = demissão. O turno dura 10 minutos.",
            "Glória ao algoritmo que sempre para.",
        ]
        for i, ln in enumerate(intro):
            col = PHOS if ("[1]" in ln or "[2]" in ln) else (WHITE if ln else PHOS)
            text(c, ln, 17, col, (W // 2, 268 + i * 26), False, "center")
        mx, my = pygame.mouse.get_pos()
        pulse = 0.5 + 0.5 * math.sin(self.t * 4)
        for btn, lab, sub, amber in ((START_BTN, "TURNO CLÁSSICO", "[ENTER]", False),
                                     (PRES_BTN, "MODO APRESENTAÇÃO", "[P]", True)):
            hot = btn.collidepoint(mx, my)
            if amber:
                fill, edge, fg = ((96, 66, 18) if hot else (64, 44, 12)), (255, int(170 + 40 * pulse), 70), AMBER
            else:
                fill, edge, fg = ((30, 90, 50) if hot else (20, 60, 34)), (int(60 + 36 * pulse), 255, int(100 + 30 * pulse)), PHOS
            pygame.draw.rect(c, fill, btn, border_radius=8)
            pygame.draw.rect(c, edge, btn, 3, border_radius=8)
            text(c, lab, 20, fg, (btn.centerx, btn.centery - 7), True, "center")
            text(c, sub, 12, fg, (btn.centerx, btn.centery + 15), False, "center")
        seq = "CURTA (fichas 1, 4, 6, 7, 8)" if not self.pres_full else "COMPLETA (as 8 fichas)"
        text(c, "Sequência da apresentação: %s   [T] alterna" % seq, 15, AMBER, (W // 2, 570), False, "center")
        text(c, "Apresentação: sem timer/demissão, votação da plateia, dicas livres, navega entre fichas",
             13, PHOS_DIM, (W // 2, 596), False, "center")
        text(c, "[M] som   [F11] tela cheia   [ESC] sair", 14, PHOS_DIM, (W // 2, 620), False, "center")
        # fita da Máquina de Turing rolando
        ty, cw = 656, 46
        shift = (self.t * 40) % cw
        for i in range(-1, W // cw + 2):
            x = int(i * cw - shift)
            n = int(i + (self.t * 40) // cw)
            sym = "01B"[(n * 7 + n // 3) % 3]
            cell = pygame.Rect(x, ty, cw, cw - 8)
            pygame.draw.rect(c, PAPER, cell)
            pygame.draw.rect(c, INK, cell, 2)
            text(c, sym if sym != "B" else "_", 22, INK, cell.center, True, "center")
        head = pygame.Rect(W // 2 - 30, ty - 12, 60, 8)
        pygame.draw.rect(c, STAMP_RED, head)
        arrowhead(c, (W // 2, ty), (0, 1), 12, STAMP_RED)
        c.blit(self.scan, (panel.x, panel.y), pygame.Rect(panel))

    # -- desenho: telas finais ----------------------------------------------------------------
    def scored_cases(self):
        return [i for i in self.order if CASES[i]["answer"] != "paradox"]

    def rank(self):
        scored = self.scored_cases()
        ok = sum(1 for i in scored if self.results[i] is True)
        ratio = ok / max(1, len(scored))
        if ratio == 1:
            return "Inspetor Turing-Completo"
        if ratio >= 0.85:
            return "Decisor Sênior"
        if ratio >= 0.55:
            return "Verificador Pleno"
        if ratio >= 0.25:
            return "Estagiário Determinístico"
        return "Candidato a Oráculo (o Departamento não possui oráculos)"

    def performance_blocks(self):
        blocks = []
        for i in self.order:
            case = CASES[i]
            r = self.results[i]
            if r is True:
                tag, col = "[ ACERTO ]", PHOS
            elif r is False:
                tag, col = "[  ERRO  ]", (255, 96, 84)
            elif r == "paradox":
                tag, col = "[PARADOXO]", AMBER
            else:
                tag, col = "[PENDENTE]", PHOS_DIM
            blocks.append(("Ficha %02d  %-12s %s" % (i + 1, case["ref"], tag), col, False, 0))
        scored = self.scored_cases()
        ok = sum(1 for i in scored if self.results[i] is True)
        blocks.append(("", PHOS, False, 4))
        if self.mode == "present":
            blocks.append(("Acertos: %d/%d    Maiorias certas da plateia: %d    Maior combo: x%d"
                           % (ok, len(scored), self.aud_score, self.best_combo), WHITE, True, 4))
        else:
            blocks.append(("Acertos: %d/%d    Infrações: %d/%d    Créditos: %d    Tempo: %s    Maior combo: x%d"
                           % (ok, len(scored), self.infractions, INFRACTION_LIMIT, self.score,
                              mmss(self.time_used), self.best_combo), WHITE, True, 4))
        blocks.append(("Classificação: " + self.rank(), AMBER, True, 4))
        return blocks

    def draw_terminal(self, c, title, blocks, footer):
        c.fill((8, 12, 10))
        bezel = pygame.Rect(26, 22, W - 52, H - 44)
        pygame.draw.rect(c, BLACK_CRT, bezel, border_radius=18)
        pygame.draw.rect(c, PHOS_DIM, bezel, 3, border_radius=18)
        text(c, title, 22, PHOS, (W // 2, 62), True, "center")
        pygame.draw.line(c, PHOS_DIM, (70, 92), (W - 70, 92), 2)
        draw_blocks(c, pygame.Rect(70, 108, W - 140, H - 108 - 80), blocks)
        text(c, footer, 15, AMBER, (W // 2, H - 52), False, "center")
        c.blit(self.scan, (0, 0))

    def draw_end(self, c):
        if self.page == 0:
            title = "RELATÓRIO FINAL - POR QUE O PROBLEMA DA PARADA É INDECIDÍVEL"
            blocks = [
                ("A_TM = { <M,w> | M é uma Máquina de Turing que aceita w }. O Problema da Parada "
                 "(M para sobre w?) tem o mesmo destino. Ambos são INDECIDÍVEIS (Turing, 1936).",
                 PHOS, False, 10),
                ("PROVA POR CONTRADIÇÃO (diagonalização):", AMBER, True, 4),
                ("1. Suponha que exista um decisor H(<M,w>) que sempre para e responde PARA ou LOOP.",
                 PHOS, False, 3),
                ("2. Construa D(<M>): execute H(<M>,<M>). Se H responder PARA, entre em loop "
                 "infinito. Se H responder LOOP, pare.", PHOS, False, 3),
                ("3. Rode D sobre a sua própria descrição <D>. Se H(<D>,<D>) = PARA, então D entra em "
                 "loop. Se H = LOOP, então D para.", PHOS, False, 3),
                ("4. Nos dois casos H errou. Contradição: H não pode existir, logo A_TM não é "
                 "decidível.", PHOS, True, 10),
                ("Observação: A_TM é Turing-reconhecível (simule M sobre w e aceite se M aceitar), mas "
                 "seu complemento não é. Se ambos fossem reconhecíveis, A_TM seria decidível.",
                 WHITE, False, 10),
                ("Foi isso que você viu na Ficha 8: nenhum carimbo está certo, porque a pergunta "
                 "'D para?' não tem resposta consistente se H existir.", AMBER, False, 0),
            ]
        elif self.page == 1:
            title = "RESUMO EDUCATIVO - O QUE ESTE TURNO ENSINOU"
            blocks = [
                ("DECIDÍVEIS (existe algoritmo que sempre para e responde certo):", AMBER, True, 3),
                ("* A_DFA: simule o DFA sobre w, em |w| passos.  [Ficha 1]", PHOS, False, 2),
                ("* E_DFA: busca em grafo por estado final alcançável.  [Ficha 3]", PHOS, False, 2),
                ("* A_CFG: algoritmo CYK sobre a forma normal de Chomsky.  [Ficha 5]", PHOS, False, 2),
                ("* Laços com limite constante de iterações sempre terminam.  [Ficha 4]", PHOS, False, 12),
                ("INDECIDÍVEIS (nenhum algoritmo resolve todos os casos):", AMBER, True, 3),
                ("* A_TM e HALT_TM: o Problema da Parada, provado por diagonalização.  [Ficha 8]",
                 (255, 120, 104), False, 2),
                ("* EQ_TM, E_TM, REGULAR_TM: indecidíveis por redução de A_TM.  [Ficha 7]",
                 (255, 120, 104), False, 2),
                ("* Teorema de Rice: toda propriedade não trivial de L(M) é indecidível.",
                 (255, 120, 104), False, 2),
                ("* Parada de programas sem limite garantido (busca de contraexemplos, Ficha 6): "
                 "em geral só semidecidível.", (255, 120, 104), False, 12),
                ("FERRAMENTAS: simulação (decisores), busca em grafo, redução entre problemas e "
                 "diagonalização.", WHITE, False, 0),
            ]
        else:
            title = "FICHA DE DESEMPENHO DO INSPETOR"
            blocks = self.performance_blocks() + [
                ("", PHOS, False, 8),
                ("Obrigado por verificar os algoritmos. O Departamento não garante que o próprio "
                 "Departamento pare.", PHOS_DIM, False, 0)]
        footer = ("[ENTER] avançar   [<-] voltar   -   página %d/3" % (self.page + 1)
                  if self.page < 2 else "[ENTER] ou [R] novo turno   [<-] voltar   [ESC] sair")
        self.draw_terminal(c, title, blocks, footer)

    def draw_fired(self, c):
        blocks = [
            ("VOCÊ FOI DEMITIDO", (255, 96, 84), True, 6),
            (self.fired_reason, WHITE, False, 12),
        ] + self.performance_blocks() + [
            ("", PHOS, False, 8),
            ("Dica: releia o Manual do Inspetor. DFAs e CFGs sempre têm decisores; só as Máquinas de "
             "Turing (e propriedades delas) trazem o indecidível.", PHOS_DIM, False, 0)]
        self.draw_terminal(c, "TURNO ENCERRADO", blocks, "[ENTER] ou [R] novo turno   [ESC] sair")


# --------------------------------------------------------------------------
# Loop principal
# --------------------------------------------------------------------------
def main():
    try:
        pygame.mixer.pre_init(22050, -16, 1, 512)
    except Exception:
        pass
    pygame.init()
    pygame.display.set_caption("TURING, PLEASE - Departamento de Verificação Algorítmica")
    try:   # SCALED: a janela 1024x768 se ajusta a qualquer projetor / tela cheia
        screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)
    except Exception:
        screen = pygame.display.set_mode((W, H))
    clock = pygame.time.Clock()
    canvas = pygame.Surface((W, H))
    game = Game()
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.1)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif game.handle_event(e) == "quit":
                running = False
        game.update(dt)
        game.draw(canvas)
        game.present(screen, canvas)
        pygame.display.flip()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
