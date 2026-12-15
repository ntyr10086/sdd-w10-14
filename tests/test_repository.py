"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("claimed_id, category, expected_ids", [
    (1, "雨傘", [3]),
    (2, "水壺", []),
])
def test_find_items_excludes_claimed_items(sample_db, claimed_id, category, expected_ids):
    repository.mark_claimed(sample_db, claimed_id, "小明")
    result = repository.find_items(sample_db, category=category)
    assert [item["id"] for item in result] == expected_ids


@pytest.mark.parametrize("missing_id", [4, 99])
def test_mark_claimed_nonexistent_id_returns_false(sample_db, missing_id):
    assert repository.mark_claimed(sample_db, missing_id, "小明") is False


@pytest.mark.parametrize("claimed_ids, expected_count", [
    ([], 0),
    ([1, 2, 3], 3),
])
def test_count_claimed_by_returns_exact_number_claimed(sample_db, claimed_ids, expected_count):
    for item_id in claimed_ids:
        repository.mark_claimed(sample_db, item_id, "小明")
    assert repository.count_claimed_by(sample_db, "小明") == expected_count


def test_count_claimed_by_ignores_other_claimers(sample_db):
    other_id = repository.add_item(sample_db, "耳機", "體育館", "白色無線耳機")
    repository.mark_claimed(sample_db, 1, "小明")
    repository.mark_claimed(sample_db, other_id, "小華")
    assert repository.count_claimed_by(sample_db, "小明") == 1

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 情境：沒有任何物品的類別，統計表也要列出來，而且總件數是 0
@pytest.mark.parametrize("empty_category", ["學生證", "耳機"])
def test_category_stats_includes_category_with_no_items(sample_db, empty_category):
    stats = {row["類別"]: row["總件數"] for row in repository.category_stats(sample_db)}
    assert stats.get(empty_category) == 0


# 情境：已被認領的物品，換別人再認領一次要失敗
def test_mark_claimed_already_claimed_item_returns_false(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    assert repository.mark_claimed(sample_db, 1, "小華") is False

# ---------------- W12 第一輪 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1

    # ---------------- W14 第一輪 ----------------
def test_w14_stats_has_raincoat(sample_db):
    names = [s["類別"] for s in repository.category_stats(sample_db)]
    assert "雨衣" in names
