"""Draw public GitHub contributions as a star chart. Python 3.10+, stdlib only."""
import json
import os
import random
import sys
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

OUT = Path(__file__).resolve().parents[1] / "assets" / "sky.svg"
QUERY = """query {
  user(login:"quzzu") { contributionsCollection {
    contributionCalendar { weeks { contributionDays { date contributionCount } } }
  } }
}"""


def calendar():
    req = Request("https://api.github.com/graphql",
                  data=json.dumps({"query": QUERY}).encode(),
                  headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                           "Content-Type": "application/json", "User-Agent": "quzzu-profile"})
    with urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError("The GitHub calendar query failed. Keeping the current chart.")
    weeks = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {date.fromisoformat(day["date"]): day["contributionCount"]
            for week in weeks for day in week["contributionDays"]}


class PublicCalendar(HTMLParser):
    """Accept a saved public GitHub calendar when bootstrapping without a token."""
    def __init__(self):
        super().__init__()
        self.ids, self.days, self.active = {}, {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a:
            self.ids[a["id"]] = date.fromisoformat(a["data-date"])
        elif tag == "tool-tip":
            self.active = self.ids.get(a.get("for"))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.active = None

    def handle_data(self, text):
        if self.active and "contribution" in text:
            number = text.strip().split()[0].replace(",", "")
            self.days[self.active] = 0 if number == "No" else int(number)



SCENE = """<linearGradient id="beam"><stop stop-color="#ffe99d" stop-opacity=".58"/><stop offset="1" stop-color="#ffb976" stop-opacity="0"/></linearGradient>
<linearGradient id="purple" x2="0" y2="1"><stop stop-color="#0d1232"/><stop offset=".45" stop-color="#292d6d"/><stop offset=".71" stop-color="#955b9a"/><stop offset=".84" stop-color="#ff9d73"/><stop offset="1" stop-color="#1f204a"/></linearGradient>
<linearGradient id="river" x2="0" y2="1"><stop stop-color="#89567d"/><stop offset=".4" stop-color="#39345f"/><stop offset="1" stop-color="#131c3e"/></linearGradient>
<linearGradient id="glass" x2="0" y2="1"><stop stop-color="#fff2bf"/><stop offset="1" stop-color="#ffad6b"/></linearGradient>
<radialGradient id="haze"><stop stop-color="#ffce72" stop-opacity=".66"/><stop offset="1" stop-color="#ff9745" stop-opacity="0"/></radialGradient>
<clipPath id="clip"><rect width="920" height="236" rx="11"/></clipPath>
<path id="star" d="M-2 -8h4v4h2v2h4v4h-4v2h-2v4h-4v-4h-2v-2h-4v-4h4v-2h2z"/>
</defs>
<style>
@keyframes twinkle{0%,100%{opacity:.32}47%{opacity:.96}}
@keyframes travel{0%{transform:translateX(-780px)}100%{transform:translateX(738px)}}
@keyframes glitter{0%,100%{opacity:.38}50%{opacity:.67}}
@keyframes glint{0%,100%{opacity:.34}55%{opacity:1}67%{opacity:.82}}
@keyframes streak{0%,45%{transform:translate(0px,0px);opacity:0}48%{transform:translate(-38px,7px);opacity:1}54%,100%{transform:translate(-114px,21px);opacity:0}}
@media(prefers-reduced-motion:no-preference){
.ambient{animation:twinkle 4s ease-in-out infinite}
.dim{animation:twinkle 3.2s ease-in-out -1.4s infinite}
.distant{animation:twinkle 5.33333s ease-in-out -1.9s infinite}
.train{animation:travel 16s linear -7s infinite}
.wake{animation:glitter 2s ease-in-out infinite}
.wakeB{animation:glitter 2.66667s ease-in-out -1.2s infinite}
.headlamp{animation:glint 3.2s ease-in-out infinite}
.shooting{animation:streak 16s linear -7s infinite}
}
</style>
<g clip-path="url(#clip)">
<rect width="920" height="236" fill="url(#purple)"/>
<use href="#star" x="34" y="28" fill="#ffca73"/>"""

def railway(add, rect, glow):
    rand = random.Random(133)
    r=rand.randint
    # City layers. Keep the skyline below the last row of the star chart.
    for depth, shade in enumerate(('7e568c','4b3d76','23254f')):
        x = -8
        while x<920:
            w = r(7,27)
            y = r(155 + depth*6,186)
            rect(x,y,w,200-y,shade)
            if r(0,3)==0:
                rect(x+3,y-4,w-6,4,shade)
            for j in range(r(1,6)):
                rect(x+r(2,w-3),r(y+2,194),2,2,rand.choice(['ffd283','e68780','aa7aab','9886cf']))
            x+=w
    for x,y in [(124,163),(346,158),(515,159),(710,166),(826,162)]:
        rect(x-2,y,5,36,'37315c')
        rect(x,y-5,1,6,'2d2b59')
        add('<g class="dim">')
        rect(x-1,y-6,3,2,'ffd4a1')
        glow(x,y-6,5)
        add('</g>')
    add('<path fill="url(#river)" d="M0 200h920v36H0z"/>')
    for layer in ('wake','wakeB'):
        add(f'<g class="{layer}">')
        for _ in range(115):
            x,y=r(0,920),r(202,235)
            rect(x,y,r(2,12),1,rand.choice(['f5a16d','c87e9a','9688c6','635699','414080']))
        add('</g>')
    # The water has fixed texture. Only the illumination follows the carriages.
    water=[]
    for _ in range(260):
        x,y=r(0,920),r(201,227)
        water.append(f'M{x} {y}h{r(3,14)}v1H{x}z')
    add('<defs><clipPath id="reflections"><path d="'+''.join(water)+'"/></clipPath></defs>')
    add('<g clip-path="url(#reflections)"><g class="train" shape-rendering="geometricPrecision">')
    add('<ellipse cx="448" cy="202" rx="273" ry="35" fill="url(#haze)"/>')
    for i in range(5):
        add(f'<ellipse cx="{280+i*88}" cy="204" rx="58" ry="25" fill="url(#haze)"/>')
    add('</g></g>')
    add('<g class="train" shape-rendering="geometricPrecision">')
    for i in range(5):
        x=238+i*88
        # Roof, vents, carriage sides, dark partitions and illuminated windows.
        rect(x,171,86,25,'141534')
        rect(x+3,169,80,2,'342952')
        rect(x+7,168,20,2,'25254d')
        rect(x+53,168,11,2,'393050')
        rect(x+1,172,84,18,'776488')
        rect(x+1,173,84,2,'d5a0a7')
        rect(x+1,187,84,3,'fa8f60')
        rect(x+1,190,84,2,'583b62')
        rect(x+9,193,11,4,'0c1026')
        rect(x+67,193,11,4,'0c1026')
        # Non-repeating window widths and warm mullions avoid a strobe at small sizes.
        rect(x+2,175,82,11,'614856')
        add(f'<path d="M{x+3} 176h80v9h-80z" fill="url(#glass)"/>')
        for off,w in ((14,3),(35,3),(51,4),(71,3)):
            rect(x+off,176,w,9,'996464')
        for j in (0,2):
            off=(20,41,61,76)[(j+i)%4]
            rect(x+off,181,3,4,'b6706b')
            rect(x+off-1,183,5,2,'b6706b')
        for off in (14,71):
            rect(x+off,186,3,5,'855369')
        add(f'<ellipse cx="{x+42}" cy="180" rx="47" ry="13" fill="url(#haze)" opacity=".4"/>')
    # Rear marker, sloped cab and headlight.
    rect(237,185,3,3,'ff7163')
    glow(237,186,8)
    add('<path d="M674 171h7v4h3v5h3v4h3v10h-16z" fill="#1a1a3b"/>')
    add('<path d="M676 175h4v3h2v3h2v3h-8z" fill="#ffda95"/>')
    rect(675,187,14,3,'ff955d')
    add('<g class="headlamp"><path fill="url(#beam)" d="M687 185l82 -10v20l-82 -6z"/>')
    glow(688,187,16)
    rect(686,185,5,4,'fff9d1')
    add('<ellipse cx="692" cy="207" rx="30" ry="11" fill="url(#haze)"/></g></g>')
    # Foreground pylons, suspended cables and bridge below the train.
    for x in range(10,933,138):
        rect(x,159,3,42,'171734')
        rect(x-7,161,17,2,'171734')
        rect(x-11,198,24,8,'141733')
        rect(x-6,204,14,32,'141733')
        rect(x-6,208,2,23,'312849')
        add(f'<path d="M{x} 159q69 14 138 0" fill="none" stroke="#28224c" stroke-width="1.5"/>')
    rect(0,195,920,5,'10132e')
    rect(0,199,920,1,'514472')
    rect(0,202,920,1,'242147')
    for x in range(5,920,18):
        rect(x,196,2,2,'534266')


def draw(days):
    if not (350 <= len(days) <= 380 and (max(days)-min(days)).days+1 == len(days)
            and all(isinstance(c, int) and c >= 0 for c in days.values())):
        raise ValueError("Incomplete calendar. Keeping the current chart.")
    start = min(days) - timedelta(days=(min(days).weekday()+1) % 7)
    first, last = min(days), max(days)
    cols = 1 + (last-start).days//7
    rand = random.Random(907)
    r = rand.randint
    active = sum(n > 0 for n in days.values())
    buf = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1840" height="472" viewBox="0 0 920 236" role="img" aria-labelledby="title desc">
<title id="title">quzzu · Contribution sky</title>
<desc id="desc">{first} 至 {last}，共 {active} 天有贡献。每列一周，从上到下为周日至周六。金色星星表示有贡献的日子。</desc>
<defs>
{SCENE}
<text font-family="Consolas,monospace" font-size="18" font-weight="bold" fill="#fff0d1" x="54" y="34">Contribution sky</text>
<text font-family="Consolas,monospace" font-size="15" fill="#c7c9ff" x="893" y="33" text-anchor="end">{first:%Y.%m} — {last:%Y.%m}</text>''']
    add = buf.append
    def rect(x,y,w,h,c):
        add(f'<path fill="#{c}" d="M{x} {y}h{w}v{h}h-{w}z"/>')
    def glow(x,y,a):
        add(f'<circle cx="{x}" cy="{y}" r="{a}" fill="url(#haze)"/>')
    add('<g shape-rendering="geometricPrecision">')
    for layer in ('dim','distant'):
        add(f'<g class="{layer}">')
        for n in range(36):
            x,y=r(215,710),r(6,41)
            rect(x,y,2,2,rand.choice(["9691de","ffc7a3","8a88cf"]))
        add('</g>')
    add('<g transform="translate(631 10)"><g class="shooting" opacity="0">')
    add('<path d="M0 0L32 -6" stroke="#ffdea7" stroke-width="1.4" opacity=".8"/>')
    glow(0,0,8)
    add('</g></g>')
    # Each grid position is a real calendar date. Only active days get stars.
    off = []
    lit = []
    for d,c in sorted(days.items()):
        w,row = divmod((d-start).days,7)
        x,y = round(32+w*856/(cols-1)),56+row*15
        if c:
            lit.append((x,y,c,d))
        else:
            off.append(f'M{x-2} {y-2}h4v4h-4z')
    add('<path fill="#b9c4ff" opacity=".29" d="' + ''.join(off) + '"/>')
    for x,y,c,d in lit:
        size = 0.72 if c == 1 else 0.80 if c < 4 else 0.9 if c < 8 else 1
        add(f'<g transform="translate({x} {y})"><title>{d} · {c}</title><g class="ambient">')
        glow(0,0,14)
        add(f'</g><use href="#star" transform="scale({size})" fill="#ffe291"/></g>')
    railway(add,rect,glow)
    add('</g></g></svg>')
    return '\n'.join(buf) + '\n'


if __name__ == "__main__":
    if len(sys.argv) == 2:
        parser = PublicCalendar()
        parser.feed(Path(sys.argv[1]).read_text(encoding="utf-8"))
        days = parser.days
    else:
        days = calendar()
    svg = draw(days)
    OUT.write_text(svg, encoding="utf-8")
    print(f"{len(days)} days, {sum(days.values())} contributions, {len(svg)} characters")
