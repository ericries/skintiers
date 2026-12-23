"""The Apify gate's blocked-host check must match hostnames, not substrings.

`"x.com" in "www.cosrx.com"` is true, so a plain substring test on the netloc
denied every fetch of the brand's own site for COSRX, Skinfix, GoodRx and
Jubliarx, all four of which this site already cites in footnotes. A DENY is
absolute and must never be worked around, which makes a false DENY expensive:
it silently removes the one source a product page is supposed to be built from.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import apify_gate  # noqa: E402


def test_real_brand_hosts_ending_in_a_blocked_domain_are_not_blocked():
    # Each of these is cited on the site today; none of them is x.com.
    for host in ("www.cosrx.com", "cosrx.com", "skinfix.com",
                 "www.goodrx.com", "www.jubliarx.com"):
        assert apify_gate.blocked_host(f"https://{host}/products/thing") is None, host


def test_blocked_domains_still_block_themselves_and_their_subdomains():
    cases = {
        "https://x.com/someone/status/1": "x.com",
        "https://mobile.x.com/someone": "x.com",
        "https://www.tiktok.com/@a/video/1": "tiktok.com",
        "https://www.instagram.com/p/abc/": "instagram.com",
        "https://www.walmart.com/ip/1": "walmart.com",
    }
    for url, expected in cases.items():
        assert apify_gate.blocked_host(url) == expected, url


def test_any_tld_patterns_match_every_storefront():
    for url in ("https://www.amazon.com/dp/B0", "https://www.amazon.co.uk/dp/B0",
                "https://smile.amazon.de/dp/B0", "https://www.pinterest.ca/pin/1"):
        assert apify_gate.blocked_host(url) is not None, url


def test_a_bare_query_still_matches_a_site_operator():
    assert apify_gate.blocked_host("site:amazon.com vitamin c serum") == "amazon."
    assert apify_gate.blocked_host("cosrx vitamin c 23 serum price") is None
