"""tools/screenshot_pages.py: the route handler serves only files of the Space folder (no browser needed)."""
import screenshot_pages as S


class FakeRequest:
    def __init__(self, url):
        self.url = url


class FakeRoute:
    def __init__(self, url):
        self.request = FakeRequest(url)
        self.fulfilled = None
        self.aborted = False

    def fulfill(self, **kw):
        self.fulfilled = kw

    def abort(self):
        self.aborted = True


def test_serves_files_of_the_folder_and_aborts_everything_else(tmp_path):
    (tmp_path / "figures").mkdir()
    (tmp_path / "index.html").write_text("<p>hi</p>", encoding="utf-8")
    (tmp_path / "figures" / "a-narrow.png").write_bytes(b"png")
    (tmp_path.parent / "secret.txt").write_text("x", encoding="utf-8")
    blocked: list = []
    handle = S.make_handler(tmp_path, blocked)

    r = FakeRoute(f"{S.ORIGIN}/index.html?x=1#top")
    handle(r)
    assert r.fulfilled["body"] == b"<p>hi</p>" and r.fulfilled["content_type"] == "text/html"
    r = FakeRoute(f"{S.ORIGIN}/figures/a-narrow.png")
    handle(r)
    assert r.fulfilled["content_type"] == "image/png"
    for url in (f"{S.ORIGIN}/../secret.txt", f"{S.ORIGIN}/missing.png", "https://example.com/x.js"):
        r = FakeRoute(url)
        handle(r)
        assert r.aborted and r.fulfilled is None
    assert len(blocked) == 3
