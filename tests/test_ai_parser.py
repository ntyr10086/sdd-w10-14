"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected
# ---------------- 第一輪：請從這裡開始加 ----------------
def test_parse_reply_extra_symbols():
    result = ai_parser.parse_reply(
        "【查詢】|【水壺】|餐廳。",
        "我的水壺不見了"
    )

    assert result == {
        "action": "查詢",
        "category": "水壺",
        "location": "餐廳",
        "item_id": None
    }


# 案例5、4：找不到允許值與空值處理
@pytest.mark.parametrize("reply, user_text", [
    ("購買|宇宙飛船|月球", "我要買宇宙飛船"),
    ("", ""),
])
def test_parse_reply_unknown_values(reply, user_text):
    result = ai_parser.parse_reply(reply, user_text)

    assert result == {
        "action": "未知",
        "category": "未知",
        "location": "未知",
        "item_id": None
    }


# ---------------- 第二輪：邊界與錯誤情況 ----------------
# P-A1：物品編號必須取自使用者原話，而不是 AI 回覆
def test_parse_item_id_from_user_text():
    result = ai_parser.parse_reply(
        "認領|未知|未知|99",
        "我要認領 3 號"
    )
    assert result["item_id"] == 3


# P-A2：出現兩個物品類別時，應取回覆中最早出現的類別
@pytest.mark.parametrize("reply, expected", [
    ("登記|水壺、雨傘|圖書館", "水壺"),
    ("登記|雨傘、水壺|圖書館", "雨傘"),
])
def test_parse_first_category(reply, expected):
    result = ai_parser.parse_reply(reply, "我撿到東西")
    assert result["category"] == expected
# ---------------- W12 第⼀輪 ----------------
@pytest.mark.parametrize("text, expected", [
("我要認領３號", "我要認領3號"),
("認領１２號", "認領12號"),
("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected
# ---------------- W14 第一輪 ----------------
@pytest.mark.parametrize(("text", "expected"), [
    ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
    ("有人撿到學生卡嗎", "查詢|學生證|未知"),
    ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
])
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected