from viewdeck import tv


def test_identifies_as_a_tv_app_on_both_systems():
    for platform, name in (("linux", "Linux"), ("win32", "Windows")):
        agent = tv.user_agent(platform)
        assert "Cobalt/" in agent and f"(Viewdeck, {name})" in agent
        assert "YouTube" not in agent


def test_only_youtube_and_google_sign_in_stay_in_the_window():
    assert tv.allowed_in_window("https://www.youtube.com/tv#/")
    assert tv.allowed_in_window("https://accounts.google.com/x")
    for url in ("https://example.com", "https://youtube.com.evil.test/", "http://youtube.com/",
                "file:///etc/passwd"):
        assert not tv.allowed_in_window(url)


def test_script_gets_the_touch_option():
    assert '{"touch": true}' in tv.script(True) and "__OPTIONS__" not in tv.script(False)
