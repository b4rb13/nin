"""Nin. Armenian companion drawings for the Instrument Serif Latin master.
Coordinates are Cartesian in a 1000 unit em. Coordinates for cursive strokes
are drawn on a deskewed grid. The final font applies the original pen angle.
"""

from pathlib import Path
from math import radians, tan
from spacing import kern

import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.svgLib.path import parse_path

ROOT = Path(__file__).parent
OUT = ROOT / "fonts"
OUT.mkdir(exist_ok=True)
VERSION = (ROOT / "VERSION").read_text().strip()
major, minor, patch = map(int, VERSION.split("."))
assert 0 <= minor < 10 and 0 <= patch < 100
FONT_VERSION = f"{major}.{minor}{patch:02d}"


def draw(d):
    p = pathops.Path()
    parse_path(d, p.getPen())
    return p


def group(*parts):
    result = pathops.Path()
    for part in parts:
        if isinstance(part, str):
            part = draw(part)
        if part is not None:
            result.addPath(pathops.simplify(part, clockwise=True))
    return pathops.simplify(result, clockwise=True)


def at(x, y, part, sx=1, sy=1):
    if isinstance(part, str):
        part = draw(part)
    return part.transform(sx, 0, 0, sy, x, y)


def box(x1, y1, x2, y2):
    return draw(f"M{x1} {y1}H{x2}V{y2}H{x1}Z")


def bar(x, y, end, h=28):
    return at(x, y, f"M0 0H{end - x - 9}q9 0 9 10v{h - 20}q0 10 -9 10H0Z")


def ellipse(x, y, w, h):
    return at(
        x,
        y,
        "M0 1C.5523 1 1 .5523 1 0S.5523 -1 0 -1S-1 -.5523 -1 0S-.5523 1 0 1Z",
        w,
        h,
    )


def counter(outer, inner):
    return pathops.op(outer, inner, pathops.PathOp.DIFFERENCE)


def design(italic):
    result = {}
    I = italic

    def glyph(ch, advance, *parts, shift=0):
        shape = group(*parts)
        assert ch not in result
        # Discard numerical slivers left by the outline union.
        clean = pathops.Path()
        for c in shape.contours:
            if abs(c.area) > 400:
                clean.addPath(c)
        result[ch] = (advance, at(shift, 0, clean))

    # A high, gently dished serif. Separate head and foot on the italic.
    def head(x, h=505, kind="low"):
        if kind == "curl":
            return at(
                x,
                h,
                "M0 -92C0 -49 -44 -47 -75 -27C-97 -12 -103 11 -90 40L-65 95Q-55 111 -45 103Q-37 97 -43 84C-58 45 -47 31 -7 24C39 16 66 -6 66 -62V-112H0Z",
            )
        if kind == "flag":
            return at(
                x,
                h,
                "M0 -125V-54C0 4 18 31 64 31C110 31 147 -7 192 15Q205 21 205 7C198 -33 165 -55 136 -51C93 -46 66 -7 66 -68V-125Z",
            )
        if kind == "tall":
            return at(
                x,
                h,
                "M0 -100V-86C0 -50 -14 -57 -44 -52Q-59 -50 -58 -40Q-58 -32 -46 -29C-8 -22 13 -12 39 1Q66 16 66 -7V-100Z",
            )
        if I and kind == "low":
            return at(
                x,
                h,
                "M0 -112C5 -50 -16 -22 -90 -167Q-107 -188 -112 -170C-77 -90 -29 11 26 11C68 11 72 -35 66 -120L66 -138H0Z",
            )
        if I and kind == "short":
            return at(x, h, "M0 -98V-11Q0 0 12 0H56Q66 0 66 -12V-98Z")
        return at(
            x,
            h,
            "M0 -86V-63Q0 -31 -25 -28L-43 -26Q-57 -24 -57 -13Q-57 0 -42 0H52Q66 0 66 -15V-86Z",
        )

    def foot(x, y=0, kind="half"):
        if I and kind == "half":
            return at(
                x,
                y,
                "M0 125C-1 38 -1 -9 51 -9C98 -9 148 61 188 167Q193 184 181 184Q173 184 166 170C123 72 67 -8 66 105L66 143H0Z",
            )
        if I and kind == "full":
            return at(x, y, "M0 99V12Q0 0 12 0H54Q66 0 66 14V99Z")
        if kind == "half":
            return at(
                x,
                y,
                "M0 98V14Q0 0 13 0H111Q124 0 124 12Q124 22 113 24L94 27Q66 30 66 64V98Z",
            )
        return at(
            x,
            y,
            "M0 90V67Q0 28 -34 26L-49 24Q-61 21 -61 11Q-61 0 -46 0H114Q127 0 127 11Q127 22 114 24L98 26Q66 30 66 66V90Z",
        )

    def post(x, h=505, y=0, top="low", bottom="half"):
        return group(
            head(x, h, top), box(x, y + 74, x + 66, h - 75), foot(x, y, bottom)
        )

    def stem(x, h=505, top="low"):
        return group(head(x, h, top), box(x, 160, x + 66, h - 74))

    # Armenian double bowls share an inner stroke. The italic has a narrower
    # turn and a long rising hairline leading into the following downstroke.
    def bowl(x, d):
        shape = (
            "M0 199V119C-1 41 11 -9 67 -9C132 -9 202 118 235 241L226 320C182 149 126 34 86 34Q66 34 66 101V199Z"
            if I
            else "M0 199V118C0 33 40 -9 101 -9C154 -9 197 25 229 70L224 144C199 71 164 32 121 32Q66 32 66 130V199Z"
        )
        return at(x, 0, shape, d / 218)

    def arch(x, d):
        shape = (
            "M0 250C48 404 104 516 184 516C235 516 253 476 253 395V105H187V393Q187 471 159 471C109 471 54 349 8 164Z"
            if I
            else "M0 418C33 471 83 514 140 514Q253 514 253 374V84H187V373C187 443 163 472 122 472C76 472 30 422 8 355Z"
        )
        return at(x + 54, 0, shape, (d + 12) / 253)

    l = 56 if I else 72
    d = 224 if I else 218
    r = l + d
    advance = 471 if I else 430
    end = "short" if I else "low"

    glyph("ս", advance, stem(l), bowl(l, d), post(r, top=end))
    glyph(
        "ա",
        advance + 201,
        stem(l),
        bowl(l, 206),
        box(l + 206, 160, l + 272, 485),
        head(l + 206, 505, end),
        bowl(l + 206, 206),
        post(l + 412, top=end),
    )
    glyph("մ", advance + 84, stem(l), bowl(l, d), post(r, 702, top="flag"))
    glyph(
        "վ",
        430 if I else 431,
        stem(l),
        bowl(l, d),
        post(r, 732, -227, "tall", "half" if not I else "full"),
    )
    glyph(
        "կ",
        428 if I else 440,
        stem(l, 732, "tall"),
        bowl(l, d),
        post(r, 505, -227, end, "full"),
    )
    glyph(
        "ն",
        advance + 24,
        stem(l + 25, 632, "curl"),
        bowl(l + 25, d),
        post(r + 25, top=end),
    )
    glyph(
        "ե",
        advance + 11,
        stem(l, 732, "tall"),
        bowl(l, d),
        bar(l + 44, 474, r + 121, 31),
        post(r, 390, 0, end),
    )
    glyph("ւ", 249 if I else 211, post(l))
    glyph(
        "լ",
        256 if I else 233,
        head(l),
        box(l, -218, l + 66, 430),
        bar(l, -222, l + 182, 32),
    )
    glyph("և", advance, stem(l, 732, "tall"), bowl(l, d), post(r, 409, 0, end, "half"))

    def bridge(ch, top=505, base=0, last=0):
        x = 51 if I else 77
        w = 245 if I else 239
        left = "tall" if top > 505 else "low"
        right = "half" if I or last else "full"
        glyph(
            ch,
            480 if I else 457,
            post(x, top, base, left, "full"),
            arch(x, w),
            box(x + w, last + 70, x + w + 66, 250),
            foot(x + w, last, right),
        )

    bridge("ո")
    bridge("հ", 732)
    bridge("ր", base=-228)
    bridge("ի", 732, -228)
    bridge("ղ", last=-228)
    glyph(
        "ը",
        457 if I else 449,
        head(l),
        box(l, -219, l + 66, 435),
        arch(l, 238),
        foot(l + 238, 0, "half" if I else "full"),
        bar(l, -222, l + 360, 33),
    )

    # Loops, crossbars and sweeping terminals.
    def oval(x, y, w, h):
        outside = draw(
            "M180 0C66 0 0 92 0 253C0 416 69 523 180 523C291 523 360 431 360 272C360 109 291 0 180 0Z"
        )
        inside = draw(
            "M186 29C258 29 287 116 287 249C287 405 252 494 174 494C101 494 73 403 73 276C73 116 109 29 186 29Z"
        )
        return at(x, y, counter(outside, inside), w / 360, h / 523)

    glyph("օ", 412, oval(26, -9, 360, 523))
    glyph(
        "ծ",
        534 if I else 451,
        oval(28, -9, 355, 490),
        bar(195, 448, 430, 29),
        "M266 458C190 529 102 594 96 645Q91 694 146 734Q160 742 166 729C178 717 136 707 157 671C192 611 281 540 337 427L332 407Z",
    )
    glyph(
        "ժ",
        473,
        oval(27, -9, 351, 495),
        box(312, 211, 378, 667),
        head(312, 732, "tall"),
        bar(335, 456, 456, 30),
    )
    glyph(
        "ք",
        491 if I else 450,
        post(83, 505, -227, "low", "full"),
        bar(1, -115, 437, 32),
        "M131 409C181 497 214 514 261 514C359 514 408 427 408 270C408 111 347 -9 243 -9Q166 -9 126 63L138 151Q175 24 246 24C307 24 338 111 338 246C338 401 312 474 248 474C188 474 151 415 142 315Z",
    )
    # The bowl of jeh rolls into the diagonal. Leave a full counter at small sizes.
    jeh = counter(
        draw(
            "M192 112C185 173 39 164 39 316C39 439 112 514 217 514C322 514 388 434 388 320C388 108 223 4 98 -152C182 -145 252 -189 323 -164Q357 -154 373 -129Q392 -119 396 -137C373 -235 259 -244 147 -218Q63 -200 33 -221Q6 -229 20 -201C71 -115 207 -14 192 112Z"
        ),
        draw(
            "M230 70C272 125 318 219 318 316C318 420 275 484 216 484C145 484 108 421 108 337C108 199 252 229 230 70Z"
        ),
    )
    glyph("ջ", 485 if I else 420, jeh)

    def ring_lower(x, y, w, h):
        return at(
            x,
            y,
            counter(
                ellipse(w / 2, h / 2, w / 2, h / 2),
                ellipse(w / 2, h / 2, w / 2 - 66, h / 2 - 29),
            ),
        )

    glyph(
        "թ",
        509 if I else 492,
        post(l, 505, -226, "low", "full"),
        "M113 401C153 479 214 514 279 514Q413 514 413 335V147H347V326Q347 475 251 475Q163 475 112 300Z",
        ring_lower(166, -9, 247, 300),
        bar(284, 261, 478, 30),
    )
    glyph(
        "բ",
        452 if I else 447,
        post(l, 505, -225, "low", "full"),
        arch(l, 237),
        box(l + 237, 160, l + 303, 296),
        bar(l + 33, 72, 423, 32),
    )
    glyph(
        "դ",
        466 if I else 451,
        post(l, 505, 0, "low", "full"),
        arch(l, 237),
        box(l + 237, -156, l + 303, 230),
        foot(l + 237, -226, "full"),
        bar(l + 265, 39, 444, 30),
    )
    for c in "գզց":
        lower = (
            "M316 210V-72Q316 -199 215 -199C168 -199 150 -161 133 -117Q119 -84 93 -99L58 -127Q46 -141 65 -161C91 -203 147 -236 211 -236C325 -236 382 -166 382 -34V210Z"
            if c == "ց"
            else group(
                foot(316, -226, "half" if c == "զ" else "full"),
                box(316, -147, 382, 220),
            )
        )
        glyph(
            c,
            464 if I else 453,
            head(316, 505, end),
            box(316, 140, 382, 440),
            lower,
            "M345 433Q280 514 211 514C87 514 27 402 27 236C27 91 85 -9 191 -9Q279 -9 335 94L328 163C301 66 260 28 212 28C141 28 100 109 100 258C100 396 136 482 210 482C262 482 300 432 328 353Z",
            bar(349, -45, 453, 32) if c == "գ" else None,
        )

    glyph(
        "է",
        330 if I else 323,
        head(l, 732, "tall"),
        box(l, 41, l + 66, 656),
        bar(l + 30, 456, 306, 33),
        at(
            l,
            0,
            "M0 86V3Q0 -14 15 -9C86 19 173 33 159 -62Q159 -89 181 -74C216 -55 233 -28 227 6C216 68 138 73 66 47V86Z",
        ),
    )
    glyph(
        "խ",
        698 if I else 672,
        post(73, 732, -228, "tall", "full"),
        bar(92, 477, 350, 28),
        box(284, 162, 350, 500),
        bowl(284, 225),
        post(509, top=end),
    )
    glyph(
        "ձ",
        436 if I else 421,
        oval(30, -9, 339, 491),
        "M66 369C83 457 143 492 259 554Q348 593 347 666Q342 678 327 666C293 590 168 609 169 654Q169 679 197 717Q201 737 183 734C128 701 95 674 99 626Q106 559 232 573C129 521 59 478 54 326Z",
        at(
            292, 0, "M0 120Q0 2 52 0H111Q126 0 126 14Q126 26 112 26Q67 27 67 139V235H0Z"
        ),
    )
    glyph(
        "ճ",
        458 if I else 436,
        oval(34, -9, 350, 464),
        bar(4, 424, 223, 30),
        "M102 437C150 603 259 738 403 738Q421 738 418 716L414 621Q413 596 396 606C333 706 215 659 142 437Z",
        box(318, 85, 384, 240),
        foot(318),
    )
    glyph(
        "յ",
        263 if I else 244,
        head(104, 505, "low"),
        box(104, -52, 170, 434),
        "M104 8V-94C104 -173 77 -194 23 -155Q8 -149 5 -163L-3 -202Q-5 -223 17 -229C125 -248 170 -176 170 -68V8Z",
    )
    glyph(
        "շ",
        418 if I else 396,
        "M26 -208C21 -129 122 -23 217 116C311 256 352 469 226 469Q117 469 75 326Q64 309 50 321L34 356C38 441 121 514 221 514C334 514 390 426 359 299C318 131 78 -68 97 -144Q103 -161 154 -161H355Q377 -161 367 -180L344 -216Q339 -226 324 -226H58Q34 -226 26 -208Z",
    )
    glyph(
        "չ",
        352,
        "M137 486Q151 520 167 512L192 496Q209 489 196 471L150 389C120 325 128 308 218 232C290 172 292 120 231 48L105 -104Q64 -156 125 -156H322Q347 -156 335 -176L309 -220Q304 -226 286 -226H63C-5 -226 4 -163 62 -97L177 49Q232 93 140 173C68 237 58 268 101 388Z",
    )
    glyph(
        "պ",
        665 if I else 649,
        stem(l),
        bowl(l, 206),
        box(l + 206, 160, l + 272, 483),
        head(l + 206, 505, end),
        bowl(l + 206, 206),
        post(l + 412, 505, -228, end, "full"),
    )
    glyph(
        "ռ",
        524 if I else 487,
        post(l, 505, 0, "low", "full"),
        arch(l, 240),
        at(
            l + 240,
            0,
            "M0 240C0 146 51 68 -11 30Q-29 22 -27 11Q-26 0 -10 0H133Q147 0 147 12Q147 22 132 25L57 30Q52 30 57 40C99 100 66 150 66 240Z",
        ),
    )
    glyph(
        "տ",
        704 if I else 678,
        stem(l),
        bowl(l, 216),
        head(l + 216, 505, end),
        box(l + 216, 75, l + 282, 440),
        foot(l + 216, 0, "half" if not I else "full"),
        arch(l + 216, 236),
        box(l + 452, 73, l + 518, 230),
        foot(l + 452, 0, "half" if I else "full"),
    )
    glyph(
        "փ",
        722 if I else 689,
        stem(l),
        bowl(l, 216),
        post(l + 216, 732, -225, "tall", "full"),
        arch(l + 216, 236),
        box(l + 452, 73, l + 518, 230),
        foot(l + 452, 0, "half" if I else "full"),
    )
    glyph(
        "ֆ",
        515 if I else 487,
        post(213, 727, -226, "short", "full"),
        "M243 727C129 727 48 669 48 575C48 474 139 419 254 407C350 397 382 325 382 223C382 111 332 24 238 24C165 24 124 79 120 169Q117 184 103 184H46Q33 184 38 162Q74 -9 245 -9C378 -9 452 93 452 238C452 383 365 448 255 466C159 482 119 519 119 595Q119 708 245 699Z",
    )

    # Capitals with a thinner return at the right and a flared foot.
    def ctop(x, y=720):
        return at(
            x,
            y,
            "M0 -105V-75Q0 -33 -38 -28L-56 -26Q-70 -25 -70 -12Q-70 0 -54 0H130Q145 0 145 -12Q145 -24 131 -26L111 -28Q75 -32 75 -75V-105Z",
        )

    def cfoot(x, y=0):
        return at(
            x,
            y,
            "M0 105V75Q0 33 -38 28L-56 26Q-70 25 -70 12Q-70 0 -54 0H130Q145 0 145 12Q145 24 131 26L111 28Q75 32 75 75V105Z",
        )

    def upper(x, y=720):
        return group(ctop(x, y), box(x, 270, x + 75, y - 93))

    def cup(x, y, w):
        return at(
            x,
            y,
            "M0 298V259C0 78 64 -9 183 -9C315 -9 365 89 365 251V291H332V248C332 94 287 29 200 29C120 29 75 86 75 244V298Z",
            w / 365,
        )

    glyph(
        "Ս",
        545,
        upper(85),
        cup(85, 0, 365),
        box(417, 246, 450, 692),
        "M417 642Q417 684 367 692L353 694Q338 695 338 708Q338 720 351 720H509Q524 720 524 708Q524 697 511 694Q450 686 450 642Z",
    )
    glyph(
        "Մ",
        643 if I else 626,
        upper(83),
        cup(83, 0, 365),
        "M415 242V642Q415 683 365 692L343 694Q329 696 329 709Q329 720 344 720H570Q586 720 586 701L594 553Q594 534 579 534Q567 534 564 549C545 638 512 689 467 689Q448 689 448 670V242Z",
    )
    glyph(
        "Կ",
        609 if I else 554,
        upper(81),
        "M81 338V326Q81 119 244 119C328 119 371 158 411 241L390 294C367 212 323 157 257 157Q156 157 156 326V338Z",
        ctop(389, 520),
        box(389, 85, 464, 430),
        cfoot(389),
    )
    glyph(
        "Խ",
        786 if I else 720,
        upper(84),
        box(84, 86, 159, 320),
        cfoot(84),
        "M140 493H353Q369 493 369 477V222Q369 30 473 30C567 30 601 88 601 241V413Q601 453 553 465Q536 467 536 480Q536 493 553 493H687Q702 493 702 481Q702 467 688 465Q634 457 634 416V214Q634 -9 461 -9Q296 -9 296 200V427Q296 461 263 461H140Z",
    )
    glyph(
        "Ա",
        610,
        upper(83),
        cup(83, 0, 365),
        ctop(397),
        box(397, 104, 472, 638),
        "M397 158C397 51 419 15 514 3Q549 -4 559 -53Q565 -69 575 -64Q585 -62 585 -49V34Q585 66 540 73Q472 82 472 160Z",
    )
    glyph(
        "Հ",
        539,
        "M501 529Q502 517 490 515Q482 514 477 527C449 605 416 644 370 644C255 644 127 428 71 249L460 148Q481 143 481 124L488 -53Q488 -67 476 -67Q465 -67 462 -51C445 25 424 53 366 68L31 159Q18 162 21 180C63 377 218 731 446 731Q471 731 474 710Z",
    )

    # Uppercase arches, return strokes and tails.
    def vault(x, w=417, y=0):
        return at(
            x,
            y,
            f"M0 405V449C0 628 65 729 {w / 2} 729C{w - 67} 729 {w} 638 {w} 445V405H{w - 75}V464C{w - 75} 632 {w - 120} 696 {w / 2} 696C127 696 75 631 75 452V405Z",
        )

    def hook(x, y, w=156, h=140):
        return at(
            x,
            y,
            "M0 0C119 0 186 -16 191 -119Q191 -133 173 -133H129Q115 -133 114 -119C109 -58 95 -32 0 -32Z",
            w / 191,
            h / 133,
        )

    def heel(x=88, y=0):
        return group(cfoot(x, y), box(x, 87 + y, x + 75, 414 + y))

    def ring(x, y, w, h, wt=75):
        return at(
            x,
            y,
            counter(
                ellipse(w / 2, h / 2, w / 2, h / 2),
                ellipse(w / 2, h / 2, w / 2 - wt, h / 2 - 32),
            ),
        )

    glyph("Օ", 573, ring(33, -9, 507, 738))
    glyph("Ո", 591, vault(86), heel(86), heel(428))
    glyph("Ռ", 692, vault(86), heel(86), heel(428), hook(466, 313, 201, 168))
    glyph("Ր", 565, vault(86, 390), heel(86), cfoot(401, 342))
    glyph("Դ", 633, vault(84, 386), cfoot(84, 373), heel(395), hook(441, 320, 172, 159))
    glyph(
        "Ղ",
        606,
        vault(84, 386),
        cfoot(84, 373),
        box(395, 5, 470, 416),
        hook(454, 36, 136, 115),
    )
    glyph(
        "Ը",
        581,
        vault(56, 408),
        cfoot(389, 371),
        box(56, 5, 131, 420),
        bar(56, 3, 389, 33),
        hook(357, 36, 205, 118),
    )
    glyph(
        "Բ",
        581,
        vault(86, 393),
        heel(86),
        box(404, 410, 479, 480),
        bar(130, 293, 359, 35),
        hook(332, 328, 221, 143),
    )
    glyph(
        "Գ",
        616,
        ring(31, 296, 443, 432),
        box(246, 296, 442, 328),
        heel(399),
        box(399, 352, 474, 523),
        hook(461, 328, 140, 149),
    )
    glyph(
        "Թ",
        760,
        vault(85, 457),
        heel(85),
        box(467, 183, 542, 427),
        ring(190, -9, 352, 432, 75),
        box(356, 391, 531, 423),
        hook(489, 423, 253, 156),
    )
    glyph(
        "Ժ",
        698,
        ring(42, -9, 451, 492),
        box(418, 223, 493, 649),
        ctop(418),
        bar(263, 451, 488, 32),
        hook(469, 483, 202, 157),
    )
    glyph(
        "Ի",
        602,
        upper(86),
        heel(86),
        cfoot(421, 198),
        "M133 405C177 489 238 520 311 520Q496 520 496 278V247H421V296C421 433 374 481 293 481C227 481 165 425 139 321Z",
    )
    glyph(
        "Ե",
        605,
        upper(86),
        cup(86, 0, 377),
        box(429, 234, 463, 298),
        bar(144, 451, 366, 33),
        hook(340, 484, 241, 127),
    )
    glyph(
        "Է",
        581,
        upper(86),
        box(86, 4, 161, 410),
        bar(86, 2, 371, 34),
        hook(350, 36, 211, 122),
        bar(135, 461, 332, 32),
        hook(309, 493, 231, 131),
    )
    glyph(
        "Լ",
        510,
        upper(86),
        box(86, 4, 161, 410),
        bar(86, 3, 325, 33),
        hook(289, 36, 201, 123),
    )
    glyph(
        "Վ",
        629,
        ctop(83, 516),
        box(83, 270, 158, 438),
        ctop(396),
        box(396, 6, 471, 653),
        hook(461, 37, 156, 121),
        "M83 311C83 137 147 82 247 82Q380 82 420 201L411 283C381 163 328 121 255 121Q158 121 158 311Z",
    )
    glyph(
        "Ծ",
        695,
        ring(77, -9, 485, 604),
        bar(200, 563, 452, 32),
        hook(435, 595, 233, 139),
        "M206 563C85 563 33 606 29 704Q29 720 43 720H94Q110 720 111 708C116 618 137 595 218 595Z",
    )
    glyph(
        "Փ",
        755,
        ring(47, 112, 661, 491, 79),
        ctop(340),
        heel(340),
        box(340, 125, 415, 640),
    )
    glyph(
        "Ք",
        710,
        ring(209, 320, 432, 409),
        heel(209),
        box(209, 294, 284, 531),
        "M309 221C147 221 111 265 105 351Q103 369 88 369H42Q25 369 28 350C32 236 127 189 311 189Z",
        bar(239, 189, 464, 32),
        hook(439, 221, 245, 137),
    )
    glyph(
        "Ֆ",
        660,
        heel(306),
        box(306, 280, 381, 718),
        "M369 721C202 746 86 670 86 550C86 432 158 376 336 376C469 376 543 335 543 202Q543 23 346 23C214 23 119 84 115 196Q114 213 100 213H51Q35 213 38 194C49 48 152 -9 349 -9C533 -9 622 74 622 212C622 351 525 412 329 412Q167 412 167 548C167 645 218 694 369 689Z",
    )
    glyph(
        "Ւ",
        510,
        upper(86),
        heel(86),
        "M135 515C316 525 386 504 398 334C404 246 424 213 478 208Q492 206 492 192Q492 178 470 178C363 178 335 207 322 326C309 453 300 485 135 483Z",
    )
    glyph(
        "Ն",
        601,
        at(
            84,
            0,
            "M140 318V503Q140 584 84 584C-45 584 -61 647 -63 706Q-63 720 -49 720H-1Q14 720 14 707C21 642 34 618 136 618H196Q215 618 215 600V308Z",
        ),
        at(
            224,
            0,
            "M0 343V255C0 102 53 -9 173 -9Q336 -9 336 239V294H261V239C261 101 235 29 169 29C98 29 75 96 75 252V343Z",
        ),
        ctop(485, 330),
    )
    glyph(
        "Պ",
        641,
        vault(71, 484),
        cfoot(71, 358),
        heel(480),
        heel(276, 167),
        box(276, 466, 351, 718),
    )
    glyph(
        "Զ",
        568,
        ring(46, 298, 464, 430),
        hook(325, 170, 224, 155),
        bar(100, 138, 344, 32),
        box(100, 0, 175, 278),
        ctop(100, 290),
        "M136 164C297 182 400 294 434 411L497 453C470 283 330 165 150 137Z",
    )
    glyph(
        "Չ",
        599,
        vault(46, 500),
        box(46, 394, 121, 423),
        "M546 446C546 301 402 169 224 122L175 139Q471 249 471 441Z",
        "M54 206Q54 224 67 223Q79 222 81 208Q89 174 158 157L493 58Q509 54 509 36V-25Q509 -39 496 -36L70 93Q54 98 54 111Z",
    )
    glyph(
        "Շ",
        576,
        "M41 592C73 697 186 740 269 726C375 710 402 604 500 605Q559 615 550 594C542 572 502 551 459 551C362 551 306 666 221 669Q115 669 65 581Q41 562 41 592Z",
        "M345 641C183 597 62 516 62 286C62 99 164 -9 310 -9C445 -9 512 68 538 193Q541 209 527 211L481 211Q468 211 464 199Q441 24 311 24C206 24 144 120 144 294Q144 579 366 604Z",
    )
    glyph(
        "Ճ",
        615,
        "M72 665C267 673 303 511 356 364L427 169Q470 43 565 27Q580 25 580 12Q580 0 564 0H438Q417 0 409 23L321 278C202 614 174 582 68 585Q48 585 48 599L49 649Q49 665 72 665Z",
        "M573 622C450 630 115 340 115 168C115 71 225 16 407 120L427 94C194 -69 37 -25 37 120C37 328 404 705 565 706Q584 706 584 687L583 639Q583 622 573 622Z",
    )
    glyph(
        "Տ",
        529,
        "M466 547Q468 529 451 528H411Q399 528 395 540C378 642 323 694 229 694C154 694 109 639 109 562C109 477 172 450 284 392C391 337 492 298 492 176C492 52 396 -9 263 -9C108 -9 46 91 33 197Q32 214 48 214H95Q107 214 108 200C124 94 173 23 282 23C375 23 423 79 423 151C423 251 369 272 238 332C125 384 41 440 41 551C41 650 111 729 236 729Q450 729 466 547Z",
    )
    glyph(
        "Յ",
        554,
        "M61 565C74 673 159 729 267 729C397 729 485 663 485 557Q485 424 345 395Q516 375 516 205C516 80 412 -9 264 -9Q44 -9 27 193Q26 209 42 209H91Q106 209 107 194Q119 23 260 23C375 23 435 94 435 211C435 336 360 379 252 379L111 373L98 333Q95 320 85 320H62Q50 320 54 338L75 457Q78 471 89 471H104Q118 471 116 453L114 416H242C350 416 405 470 405 559Q405 697 265 697Q152 697 138 559Q135 546 122 546H76Q59 546 61 565Z",
    )
    glyph(
        "Ց",
        603,
        ring(89, 411, 403, 318),
        "M32 356Q97 446 255 446C450 446 562 380 562 210C562 67 449 -9 281 -9Q57 -9 25 220Q23 235 38 235H88Q103 235 104 219C120 77 181 24 294 24C418 24 480 91 480 214C480 355 391 411 272 411Q144 411 107 326Q104 316 88 322L42 337Q26 342 32 356Z",
    )
    glyph(
        "Ձ",
        629,
        "M37 509C46 650 144 729 279 729C428 729 512 647 512 503C512 327 348 -9 160 -9Q31 -9 31 115C31 204 111 275 202 275C370 275 417 55 536 55Q568 55 591 73Q608 76 604 59C588 22 548 -9 499 -9C365 -9 301 205 163 205Q70 205 70 115Q70 34 171 34C310 34 430 324 430 490Q430 695 282 695Q130 695 119 508Q118 493 104 493H51Q36 493 37 509Z",
    )
    glyph(
        "Ջ",
        640,
        hook(382, 161, 220, 154),
        bar(116, 129, 401, 32),
        box(101, 0, 176, 238),
        ctop(101, 266),
        "M141 151C365 213 474 307 474 489Q474 695 289 695C183 695 98 631 121 494C250 524 372 486 372 384Q372 223 143 140L133 172C280 244 290 305 290 364C290 441 177 465 67 424C-11 606 121 729 292 729C461 729 554 640 554 514C554 252 322 153 150 121Z",
    )
    glyph(
        "֏",
        584,
        vault(70, 415),
        box(410, 0, 485, 440),
        bar(240, 157, 558, 33),
        bar(240, 279, 558, 33),
    )
    glyph(
        "֊",
        309,
        "M19 274H80Q178 191 277 234Q302 239 287 215C238 170 95 175 19 255Q9 268 19 274Z",
    )
    glyph(
        "՝",
        62,
        "M-131 707Q-141 730 -116 740L-78 755Q-62 761 -58 742L-20 573Q-17 555 -36 550Q-48 547 -53 559Z",
    )
    glyph(
        "՛",
        62,
        "M-89 741Q-88 756 -73 755L-25 743Q-8 738 -17 724L-93 564Q-100 550 -114 554Q-124 559 -121 575Z",
    )
    glyph(
        "՚",
        76,
        "M-112 575C-68 599 -54 640 -84 654Q-145 657 -135 707C-126 766 -36 762 -35 690Q-35 598 -106 557Q-127 554 -112 575Z",
    )
    glyph(
        "՞",
        113,
        "M-155 555Q-165 555 -165 572Q-166 751 -57 751C50 751 53 609 -55 622Q-70 632 -55 641C-6 669 -47 737 -87 678Q-129 627 -126 574Q-127 555 -140 555Z",
    )
    glyph(
        "՜",
        113,
        "M-168 576C-174 690 -21 643 -9 733Q5 759 20 739C46 623 -113 658 -135 566Q-155 540 -168 576Z",
    )
    glyph(
        "՟",
        163,
        "M-80 741Q-50 741 -69 720C-174 686 -135 605 -43 605H79Q104 606 104 589Q104 570 81 570H-50C-238 570 -256 741 -80 741Z",
    )

    glyph("։", 220, ellipse(110, 58, 47, 51), ellipse(110, 394, 47, 51))
    return result


def build(italic):
    style = "Italic" if italic else "Regular"
    filename = "italic" if italic else "normal"
    font = TTFont(
        ROOT / "source" / f"instrument-serif-latin-400-{filename}.woff2",
        recalcTimestamp=False,
    )
    shapes = design(italic)
    order = font.getGlyphOrder().copy()
    for c, (width, shape) in shapes.items():
        assert not font.getBestCmap().get(ord(c))
        shape = shape.transform(1, 0, tan(radians(-font["post"].italicAngle)), 1, 0, 0)
        name = f"uni{ord(c):04X}"
        pen = TTGlyphPen(None)
        shape.draw(Cu2QuPen(pen, 0.6))
        g = pen.glyph()
        g.recalcBounds(font["glyf"])
        font["glyf"][name] = g
        font["hmtx"][name] = width, g.xMin
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[ord(c)] = name
        order.append(name)
    font.setGlyphOrder(order)
    kern(font, shapes, italic)
    font["OS/2"].recalcUnicodeRanges(font)
    name = font["name"]
    psname = "Nin-" + style
    for k, v in {
        0: name.getDebugName(0)
        + "; Armenian additions Copyright 2026 The Nin Project Authors (https://github.com/b4rb13/nin).",
        1: "Nin",
        2: style,
        3: f"{FONT_VERSION};NONE;{psname}",
        4: "Nin " + style,
        5: f"Version {FONT_VERSION}",
        6: psname,
        8: "The Nin Project Authors",
        9: "The Instrument Serif Project Authors and the Nin Project Authors",
        10: "An Armenian and Latin display serif based on Instrument Serif.",
        11: "https://github.com/b4rb13/nin",
        16: "Nin",
        17: style,
        13: "Licensed under the SIL Open Font License, Version 1.1.",
        14: "https://openfontlicense.org/",
    }.items():
        name.setName(v, k, 3, 1, 0x409)
    font["head"].fontRevision = float(FONT_VERSION)
    font.flavor = None
    font.save(OUT / (psname + ".ttf"))
    font.flavor = "woff2"
    font.save(OUT / (psname + ".woff2"))
    print(style, len(shapes), "".join(sorted(shapes)))


if __name__ == "__main__":
    for italic in (False, True):
        build(italic)
