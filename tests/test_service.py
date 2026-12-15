"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest
import repository
import service
from config import MAX_CLAIMS_PER_PERSON

# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
# 案例 2：一句話 → 假 AI 解讀 → 登記
@pytest.mark.parametrize("text, ai_answer", [
    ("我在餐廳撿到一張學生證", "登記|學生證|餐廳"),
    ("我在圖書館撿到一把雨傘", "登記|雨傘|圖書館"),
])
def test_handle_message_register(db, fake_ai, text, ai_answer):
    ask = fake_ai({text: ai_answer})
    assert service.handle_message(db, text, None, ask)["ok"] is True


# 案例 3：類別是空值時不能登記
@pytest.mark.parametrize("category", [None, ""])
def test_report_found_empty_category(db, category):
    assert service.report_found(db, category, "操場")["ok"] is False


# 案例 6：同一件物品不能被認領兩次
@pytest.mark.parametrize("second_claimer", ["王小明", "李小華"])
def test_claim_same_item_twice(sample_db, second_claimer):
    service.claim(sample_db, 1, "王小明")
    assert service.claim(sample_db, 1, second_claimer)["ok"] is False

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# P-S1：同一人已認領到上限後，再認領下一件應該被拒絕
def test_claim_over_limit(db):
    for _ in range(MAX_CLAIMS_PER_PERSON + 1):
        service.report_found(db, "鑰匙", "體育館")
    for item_id in range(1, MAX_CLAIMS_PER_PERSON + 1):
        service.claim(db, item_id, "王小明")
    assert service.claim(db, MAX_CLAIMS_PER_PERSON + 1, "王小明")["ok"] is False


# P-S2：描述超過 50 字（51 字、60 字）時應該登記失敗
@pytest.mark.parametrize("length", [51, 60])
def test_report_found_description_too_long(db, length):
    assert service.report_found(db, "耳機", "操場", "黑" * length)["ok"] is False


# P-S3：地點是空值時應該登記失敗
@pytest.mark.parametrize("location", [None, ""])
def test_report_found_empty_location(db, location):
    assert service.report_found(db, "水壺", location)["ok"] is False

# ---------------- W12 第一輪 ----------------#
def test_w12_count_waiting(sample_db): 
    assert service.count_waiting(sample_db) == 3

# ---------------- W14 第一輪 ----------------
def test_w14_report_message_has_office_hours(db):
    result = service.report_found(db, "雨傘", "圖書館")
    assert result["ok"] is True
    assert "9:00" in result["message"]