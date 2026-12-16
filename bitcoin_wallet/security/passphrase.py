"""Random passphrase generator (e.g. 'MapleRiverStormOpalSage')."""

import secrets

import requests

from ..config import HTTP_HEADERS, WORDLIST_URL

# used when the online word list can't be downloaded
FALLBACK_WORDS = (
    'amber anchor apple arrow aspen basil birch canyon cedar cliff cloud coral '
    'crane crimson dawn delta ember falcon feather forest garnet glacier granite '
    'harbor hazel hollow ivory jasper juniper lagoon lantern lunar maple marsh '
    'meadow mesa meteor mirage moss nectar nova oasis onyx opal orchid pebble '
    'phoenix pine prairie quartz raven reef ridge river sage shadow shore sierra '
    'silver sky slate sparrow spring storm summit sunset thistle thunder tide '
    'timber topaz tundra valley velvet violet willow zephyr'
).split()

_cached_words = None


def _load_words():
    global _cached_words
    if _cached_words is None:
        try:
            response = requests.get(WORDLIST_URL, headers=HTTP_HEADERS, timeout=5)
            response.raise_for_status()
            words = [w for w in response.text.split() if w.isalpha() and len(w) > 2]
            if len(words) >= 1000:
                _cached_words = words
        except requests.RequestException as error:
            print('Word list unavailable, using built-in one:', error)
    return _cached_words or FALLBACK_WORDS


def generate_passphrase() -> str:
    words = _load_words()
    # the fallback list is small, so use more words to keep similar strength
    count = 5 if words is not FALLBACK_WORDS else 9
    # `secrets`, not `random`: passwords must come from a CSPRNG
    return ''.join(secrets.choice(words).title() for _ in range(count))
