"""測試 LabelMapper 類別"""
import pytest
from app.core.label_mapper import LabelMapper, COCO_LABELS_ZH_TW


@pytest.mark.unit
class TestLabelMapper:
    """LabelMapper 單元測試"""

    def test_to_chinese_valid_label(self):
        """測試英文標籤轉繁體中文 - 有效標籤"""
        mapper = LabelMapper()

        assert mapper.to_chinese("person") == "人"
        assert mapper.to_chinese("car") == "汽車"
        assert mapper.to_chinese("dog") == "狗"
        assert mapper.to_chinese("cat") == "貓"

    def test_to_chinese_invalid_label(self):
        """測試英文標籤轉繁體中文 - 無效標籤"""
        mapper = LabelMapper()

        # 不存在的標籤應返回原始值
        assert mapper.to_chinese("unknown_object") == "unknown_object"
        assert mapper.to_chinese("") == ""

    def test_to_english_valid_label(self):
        """測試繁體中文轉英文標籤 - 有效標籤"""
        mapper = LabelMapper()

        assert mapper.to_english("人") == "person"
        assert mapper.to_english("汽車") == "car"
        assert mapper.to_english("狗") == "dog"
        assert mapper.to_english("貓") == "cat"

    def test_to_english_invalid_label(self):
        """測試繁體中文轉英文標籤 - 無效標籤"""
        mapper = LabelMapper()

        # 不存在的中文標籤應返回原始值
        assert mapper.to_english("未知物件") == "未知物件"
        assert mapper.to_english("") == ""

    def test_bidirectional_conversion(self):
        """測試雙向轉換一致性"""
        mapper = LabelMapper()

        # 英文 -> 中文 -> 英文
        for english_label in ["person", "car", "bicycle", "laptop"]:
            chinese = mapper.to_chinese(english_label)
            back_to_english = mapper.to_english(chinese)
            assert back_to_english == english_label

    def test_all_coco_labels_covered(self):
        """測試所有 COCO 標籤都有翻譯"""
        mapper = LabelMapper()

        # 確保所有標籤都能正確轉換
        for english, chinese in COCO_LABELS_ZH_TW.items():
            assert mapper.to_chinese(english) == chinese
            assert mapper.to_english(chinese) == english

    def test_static_method(self):
        """測試靜態方法可以直接調用"""
        # 不需要實例化即可使用
        assert LabelMapper.to_chinese("person") == "人"
        assert LabelMapper.to_english("人") == "person"

    def test_case_sensitivity(self):
        """測試大小寫敏感性"""
        mapper = LabelMapper()

        # COCO 標籤是小寫的
        assert mapper.to_chinese("Person") == "Person"  # 應返回原始值
        assert mapper.to_chinese("person") == "人"
