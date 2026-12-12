"""Bonus B1 — test sticky canary: assign một lần theo session, không bốc thăm lại mỗi lượt."""

from lab.canary import StickyRouter


def test_assign_sticky_when_percent_increases():
    """Tăng 5% -> 25% không được đổi cohort của session đã gán."""
    router = StickyRouter(salt="test-sticky")
    router.set_percent(5)
    # Tìm session luôn rơi vào bucket >= 5 (ổn định) rồi tăng % vẫn giữ stable.
    stable_sid = None
    for i in range(500):
        sid = f"s-stable-{i}"
        if router.bucket(sid) >= 5:
            stable_sid = sid
            break
    assert stable_sid is not None
    assert router.assign(stable_sid) == "stable"
    router.set_percent(25)
    assert router.assign(stable_sid) == "stable", "không được re-roll khi tăng tỉ lệ canary"


def test_assign_does_not_reroll_each_turn():
    """Mỗi lượt gọi assign với cùng session_id phải trả cùng cohort (sticky)."""
    router = StickyRouter(salt="test-reroll")
    router.set_percent(50)
    sid = "open-ticket-1"
    first = router.assign(sid)
    for _ in range(20):
        assert router.assign(sid) == first


def test_abort_drains_canary_and_routes_new_to_stable():
    router = StickyRouter(salt="test-abort")
    router.set_percent(100)
    c1 = router.assign("canary-a")
    c2 = router.assign("canary-b")
    assert c1 == c2 == "canary"
    draining = router.abort()
    assert draining == sorted(["canary-a", "canary-b"])
    assert router.assign("canary-a") == "canary"  # session cũ vẫn sticky
    assert router.assign("brand-new") == "stable"
