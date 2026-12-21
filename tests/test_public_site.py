"""Guards for the public GitHub Pages site (legal pages and deploy staging)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_HTML = ["index.html", "privacy-policy.html", "terms-of-service.html"]
WORKFLOW = ROOT / ".github" / "workflows" / "deploy-pages.yml"


def test_public_html_has_no_em_or_en_dashes():
    for name in PUBLIC_HTML:
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "\u2014" not in text, f"em dash in {name}"
        assert "\u2013" not in text, f"en dash in {name}"
        for ent in ("&mdash;", "&ndash;", "&#8212;", "&#8211;", "&#x2014;", "&#x2013;"):
            assert ent not in text.lower(), f"dash entity {ent} in {name}"


def test_pages_deploy_uploads_only_staged_site_dir():
    wf = WORKFLOW.read_text(encoding="utf-8")
    m = re.search(r"upload-pages-artifact@v\d+\s+with:\s+path:\s*(\S+)", wf)
    assert m, "upload-pages-artifact step not found"
    assert m.group(1) == "_site", "Pages must publish the staged _site dir, never the repo root"
    for name in PUBLIC_HTML:
        assert name in wf, f"{name} not staged for Pages"
    for private in ("docs", "tests", "agent", "supabase"):
        assert not re.search(rf"cp\s+[^\n]*\b{private}\b", wf), f"{private} must not be staged"
    assert not re.search(r"cp\s+-[a-zA-Z]*[rRa]|rsync", wf), "no recursive copy into _site"


def test_legal_pages_list_active_providers_only():
    privacy = (ROOT / "privacy-policy.html").read_text(encoding="utf-8")
    terms = (ROOT / "terms-of-service.html").read_text(encoding="utf-8")
    assert "SportsDataIO" in privacy and "SportsDataIO" in terms
    assert "Sportradar" not in privacy and "Sportradar" not in terms
    for vendor in ("Stripe", "Vercel", "Resend", "Google"):
        assert vendor in privacy, f"{vendor} missing from privacy policy"
    assert "February 21, 2026" in privacy and "February 21, 2026" in terms
    assert "support@getnorma.app" in privacy and "support@getnorma.app" in terms


def test_index_does_not_reference_missing_support_page():
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "support and" not in index.lower()


def test_privacy_policy_accuracy_clauses():
    privacy = (ROOT / "privacy-policy.html").read_text(encoding="utf-8")
    assert "permanently removes all your data" not in privacy
    assert "13 months" in privacy
    assert "bets@getnorma.app" in privacy and "Gmail API" in privacy
    assert "No Polymarket private key is requested" in privacy
    assert "updated effective date" not in privacy
    assert "Last updated" in privacy
