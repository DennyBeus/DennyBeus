"""Read the public English portfolio without running scripts or loading embeds."""

from html.parser import HTMLParser
from urllib.parse import urlsplit
from urllib.request import urlopen
from xml.etree.ElementTree import ParseError, TreeBuilder

SITE = "https://dennybeus.github.io/"
VOID = set("area base br col embed hr img input link meta param source track wbr".split())


class _Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tree = TreeBuilder()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.tree.start(tag, dict(attrs))
            self.tags.append(tag)

    def handle_endtag(self, tag):
        if tag not in VOID:
            if not self.tags or tag != self.tags.pop():
                raise ValueError(f"Unexpected closing tag: {tag}")
            self.tree.end(tag)

    def handle_data(self, data):
        self.tree.data(data)


def _required(parent, path):
    items = parent.findall(path)
    if not items:
        raise ValueError(f"Missing portfolio elements: {path}")
    return items


def _one(parent, path):
    (item,) = _required(parent, path)
    return item


def _text(element):
    value = " ".join("".join(element.itertext()).split())
    if not value:
        raise ValueError(f"Empty portfolio element: {element.tag} {element.attrib}")
    return value


def _url(element):
    url = element.get("href") or ""
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or any(c.isspace() or not c.isprintable() or c in '\\<>"' for c in url)
    ):
        raise ValueError(f"Invalid portfolio link: {url!r}")
    return url


def _cards(page, section):
    cards = []
    for card in _required(page, f".//section[@aria-labelledby='{section}']//div[@class='card']"):
        link = _one(card, ".//a[@class='card-name']")
        (description,) = [p for p in card.findall("p") if p.get("class") != "card-more"]
        cards.append({"name": _text(link), "url": _url(link), "description": _text(description)})
    return cards


def parse_portfolio(html: str) -> dict:
    parser = _Page()
    try:
        parser.feed(html)
        parser.close()
        if parser.tags:
            raise ValueError("Incomplete portfolio HTML")
        page = parser.tree.close()
    except (AssertionError, ParseError) as error:
        raise ValueError("Invalid portfolio HTML") from error
    if page is None or page.tag != "html" or page.get("lang") != "en":
        raise ValueError("Expected the English portfolio")

    header = _one(page, ".//header")
    links = {"Website": SITE}
    for link in _required(header, ".//ul[@class='links']//a"):
        name = _text(link)
        if name in links:
            raise ValueError(f"Duplicate contact: {name}")
        links[name] = _url(link)
    newsletter = _one(page, ".//section[@aria-labelledby='newsletter']")
    links[_text(_one(newsletter, "h2"))] = _url(_one(newsletter, ".//a"))
    if missing := {"GitHub", "LinkedIn", "Telegram", "Beus Research"} - links.keys():
        raise ValueError(f"Missing portfolio links: {missing}")

    experience = []
    for entry in _required(page, ".//ul[@class='xp-list']/li"):
        dates = _one(entry, "span[@class='xp-when']")
        entry.remove(dates)
        experience.append({"name": _text(entry), "dates": _text(dates)})

    return {
        "name": _text(_one(header, "h1")),
        "title": _text(_one(header, "p[@class='title-line']")),
        "bio": _text(_one(header, "p[@class='bio']")),
        "links": links,
        "skills": [_text(tag) for tag in _required(page, ".//li[@class='tag']")],
        "projects": _cards(page, "projects"),
        "services": _cards(page, "products"),
        "experience": experience,
    }


def fetch_portfolio() -> dict:
    with urlopen(SITE, timeout=20) as response:
        if response.url != SITE:
            raise ValueError(f"Unexpected portfolio redirect: {response.url}")
        return parse_portfolio(response.read().decode("utf-8"))
