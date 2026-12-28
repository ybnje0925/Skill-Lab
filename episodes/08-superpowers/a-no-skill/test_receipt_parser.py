"""Unit tests for receipt_parser (Korean mart receipt & order history parser)."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from receipt_parser import (
    ParsedItem,
    ParseResult,
    classify_non_food,
    parse_line,
    parse_receipt,
)


class TestSingleLineParsing(unittest.TestCase):
    def test_pos_3col_with_spec_multiplier_and_tax_exempt(self) -> None:
        item = parse_line("001 *서울우유 나100% 1L*2입 5,980 1 5,980")
        assert item is not None
        self.assertEqual(item.name, "서울우유 나100%")
        self.assertTrue(item.tax_exempt)
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.unit_price, 5980)
        self.assertEqual(item.total_price, 5980)
        self.assertEqual(item.net_price, 5980)
        self.assertFalse(item.is_non_food)
        assert item.spec is not None
        self.assertEqual(item.spec.unit_value, 1.0)
        self.assertEqual(item.spec.unit, "L")
        self.assertEqual(item.spec.pack_count, 2)
        self.assertEqual(item.spec.pack_unit, "입")
        self.assertEqual(item.spec.base_unit, "ml")
        self.assertEqual(item.spec.per_item_base_amount, 2000.0)
        self.assertEqual(item.spec.total_base_amount, 2000.0)

    def test_unicode_multiply_and_order_quantity(self) -> None:
        item = parse_line("농심 신라면 120g×5입(멀티) 4,500원 2개")
        assert item is not None
        self.assertIn("신라면", item.name)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.total_price, 4500)
        assert item.spec is not None
        self.assertEqual(item.spec.unit_value, 120.0)
        self.assertEqual(item.spec.unit, "g")
        self.assertEqual(item.spec.pack_count, 5)
        self.assertEqual(item.spec.per_item_base_amount, 600.0)
        self.assertEqual(item.spec.total_base_amount, 1200.0)

    def test_online_comma_segments_with_egg_count(self) -> None:
        item = parse_line("[새벽배송] 곰곰 무항생제 신선한 대란 30구, 1개, 7,890원")
        assert item is not None
        self.assertEqual(item.name, "곰곰 무항생제 신선한 대란")
        self.assertIn("새벽배송", item.tags)
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.total_price, 7890)
        self.assertFalse(item.is_non_food)
        assert item.spec is not None
        self.assertEqual(item.spec.unit_value, 30.0)
        self.assertEqual(item.spec.unit, "구")
        self.assertEqual(item.spec.base_unit, "ea")
        self.assertEqual(item.spec.total_base_amount, 30.0)

    def test_online_one_plus_one_doubles_received_quantity(self) -> None:
        item = parse_line("[1+1] CJ 햇반 210g*6입 1개 7,980원")
        assert item is not None
        self.assertEqual(item.name, "CJ 햇반")
        self.assertTrue(item.is_one_plus_one)
        assert item.promotion is not None
        self.assertEqual(item.promotion.buy_count, 1)
        self.assertEqual(item.promotion.free_count, 1)
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.paid_quantity, 1)
        self.assertEqual(item.free_quantity, 1)
        self.assertEqual(item.received_quantity, 2)
        assert item.spec is not None
        self.assertEqual(item.spec.per_item_base_amount, 1260.0)
        self.assertEqual(item.spec.total_base_amount, 2520.0)

    def test_two_plus_one_and_korean_promo_word(self) -> None:
        item = parse_line("하림 닭가슴살 100g 10팩 (2+1 행사) / 2개 / 25,800원")
        assert item is not None
        assert item.promotion is not None
        self.assertFalse(item.is_one_plus_one)
        self.assertEqual(item.promotion.buy_count, 2)
        self.assertEqual(item.promotion.free_count, 1)
        self.assertEqual(item.paid_quantity, 2)
        self.assertEqual(item.free_quantity, 1)
        self.assertEqual(item.received_quantity, 3)

        item_kr = parse_line("오리온 초코파이 12입 원플러스원 1박스 4,800원")
        assert item_kr is not None
        self.assertTrue(item_kr.is_one_plus_one)
        self.assertEqual(item_kr.received_quantity, 2)

    def test_promo_false_positive_guards(self) -> None:
        beef = parse_line("횡성 한우 1+등급 등심 300g 29,900 1 29,900")
        assert beef is not None
        self.assertIsNone(beef.promotion)
        self.assertFalse(beef.is_one_plus_one)
        self.assertIn("1+등급", beef.name)
        assert beef.spec is not None
        self.assertEqual(beef.spec.per_item_base_amount, 300.0)

        bonus = parse_line("다우니 초고농축 섬유유연제 1L+200ml, 1개, 11,900원")
        assert bonus is not None
        self.assertIsNone(bonus.promotion)
        self.assertTrue(bonus.is_non_food)
        self.assertEqual(bonus.non_food_category, "세제/청소")
        assert bonus.spec is not None
        self.assertEqual(bonus.spec.unit_value, 1.0)
        self.assertEqual(bonus.spec.unit, "L")
        self.assertEqual(bonus.spec.bonus_value, 200.0)
        self.assertEqual(bonus.spec.bonus_unit, "ml")
        self.assertEqual(bonus.spec.per_item_base_amount, 1200.0)

    def test_count_times_pack_and_length_rolls(self) -> None:
        wipes = parse_line("베베숲 아기 물티슈 70매*10팩 1박스 14,900원")
        assert wipes is not None
        self.assertTrue(wipes.is_non_food)
        self.assertEqual(wipes.non_food_category, "욕실/위생")
        assert wipes.spec is not None
        self.assertEqual(wipes.spec.unit_value, 70.0)
        self.assertEqual(wipes.spec.unit, "매")
        self.assertEqual(wipes.spec.pack_count, 10)
        self.assertEqual(wipes.spec.per_item_base_amount, 700.0)

        tissue = parse_line("크리넥스 3겹 데코&소프트 27m*30롤 19,900 1 19,900")
        assert tissue is not None
        self.assertTrue(tissue.is_non_food)
        assert tissue.spec is not None
        self.assertEqual(tissue.spec.unit_value, 27.0)
        self.assertEqual(tissue.spec.unit, "m")
        self.assertEqual(tissue.spec.pack_count, 30)
        self.assertEqual(tissue.spec.pack_unit, "롤")
        self.assertEqual(tissue.spec.base_unit, "cm")
        self.assertEqual(tissue.spec.per_item_base_amount, 81000.0)


class TestNonFoodClassification(unittest.TestCase):
    def test_scent_and_ingredient_non_food_items(self) -> None:
        cases = [
            ("퐁퐁 레몬 주방세제 1L", True, "세제/청소"),
            ("도브 우유 비누 100g*4입", True, "화장품/퍼스널케어"),
            ("려 녹차 샴푸 500ml", True, "화장품/퍼스널케어"),
            ("재사용 종량제봉투 20L", True, "종량제/봉투"),
            ("쿠킹호일 30cm*20m", True, "주방용품"),
            ("KF94 마스크 대형 50매", True, "의약외품/건강용품"),
            ("에너자이저 AA 건전지 12입", True, "가전/전자/건전지"),
            ("이나바 챠오 츄르 참치맛 14g*4개입", True, "반려동물"),
            ("신신파스 아렉스 대형 6매", True, "의약외품/건강용품"),
        ]
        for text, expected, expected_cat in cases:
            res = classify_non_food(text)
            self.assertEqual(res.is_non_food, expected, f"Failed for {text}")
            self.assertEqual(res.non_food_category, expected_cat, f"Wrong cat for {text}")

    def test_tricky_food_items_not_misclassified(self) -> None:
        foods = [
            "파리바게뜨 실키 롤케이크 1개",
            "농심 육개장 사발면 컵라면 86g*6입",
            "비비고 물만두 350g*2입",
            "데체코 스파게티 파스타면 500g",
            "풀무원 국산콩 두부 300g",
            "식용 베이킹소다 500g",
            "서울우유 생크림 500ml",
            "엑스트라버진 올리브오일 500ml",
            "숯불 닭갈비 400g",
            "청정원 치즈볼 300g",
            "머스크멜론 1통",
            "매일 앱솔루트 분유 800g",
        ]
        for text in foods:
            res = classify_non_food(text)
            self.assertFalse(res.is_non_food, f"Misclassified food as non-food: {text} ({res})")

    def test_custom_keyword_overrides(self) -> None:
        item = parse_line("특수원예영양제 500ml 5,000원", extra_non_food_keywords=["원예영양제"])
        assert item is not None
        self.assertTrue(item.is_non_food)

        item2 = parse_line("유기농 티슈빵 200g 4,000원", extra_food_keywords=["티슈빵"])
        assert item2 is not None
        self.assertFalse(item2.is_non_food)


class TestFullReceiptParsing(unittest.TestCase):
    def test_offline_emart_style_receipt_multiline_and_discount(self) -> None:
        receipt = """
        이마트 성수점
        사업자번호: 206-86-50913
        거래일시: 2026-03-15 14:22:10
        ----------------------------------------
        상품명                단가   수량    금액
        ----------------------------------------
        001 *서울우유 나100% 1L*2입
            8801115114154    5,980    1    5,980
        002 [1+1] 풀무원 국산콩 두부 300g    2,480    2    4,960
            └ 1+1 행사할인 -2,480
        003 크리넥스 3겹 데코&소프트 27m*30롤  19,900   1   19,900
        004 농심 신라면 120g×5입              4,500    2    9,000
        005 재사용 종량제봉투 20L               750    1      750
        ----------------------------------------
        면세물품가액                         5,980
        과세물품가액                        29,209
        부가세                               2,921
        합계                                38,110
        신용카드 결제                       38,110
        감사합니다.
        """
        result: ParseResult = parse_receipt(receipt)
        self.assertEqual(result.summary.total_items, 5)
        self.assertEqual(result.summary.food_items, 3)
        self.assertEqual(result.summary.non_food_items, 2)
        self.assertEqual(result.summary.one_plus_one_items, 1)
        self.assertEqual(result.summary.total_gross_price, 40590)
        self.assertEqual(result.summary.total_discount, 2480)
        self.assertEqual(result.summary.total_net_price, 38110)
        self.assertEqual(result.summary.food_net_price, 5980 + 2480 + 9000)
        self.assertEqual(result.summary.non_food_net_price, 19900 + 750)

        # Verify multi-line barcode & price merge on item 1
        milk: ParsedItem = result.items[0]
        self.assertEqual(milk.barcode, "8801115114154")
        self.assertEqual(milk.net_price, 5980)
        self.assertTrue(milk.tax_exempt)

        # Verify POS 1+1 discount attachment on item 2
        tofu = result.items[1]
        self.assertTrue(tofu.is_one_plus_one)
        assert tofu.promotion is not None
        self.assertTrue(tofu.promotion.discount_applied)
        self.assertEqual(tofu.quantity, 2)
        self.assertEqual(tofu.paid_quantity, 1)
        self.assertEqual(tofu.free_quantity, 1)
        self.assertEqual(tofu.received_quantity, 2)
        self.assertEqual(tofu.discount_amount, 2480)
        self.assertEqual(tofu.net_price, 2480)
        assert tofu.spec is not None
        self.assertEqual(tofu.spec.total_base_amount, 600.0)

    def test_online_coupang_kurly_order_history(self) -> None:
        order_text = """
        로켓프레시
        주문일: 2026.03.16 (월)
        주문번호: 1234567890
        배송완료
        [새벽배송] 곰곰 무항생제 신선한 대란 30구, 1개, 7,890원
        [특가][1+1] 비비고 왕교자 1.05kg
        11,980원 · 1개
        다우니 초고농축 섬유유연제 어도러블 1L, 2개, 15,800원
        코카콜라 제로 355ml*24캔 / 1박스 / 19,500원
        배송비 0원
        총 결제금액 55,170원
        """
        result = parse_receipt(order_text)
        self.assertEqual(result.summary.total_items, 4)
        self.assertEqual(result.summary.food_items, 3)
        self.assertEqual(result.summary.non_food_items, 1)
        self.assertEqual(result.summary.one_plus_one_items, 1)
        self.assertEqual(result.summary.total_net_price, 55170)

        dumpling = result.items[1]
        self.assertEqual(dumpling.name, "비비고 왕교자")
        self.assertTrue(dumpling.is_one_plus_one)
        self.assertEqual(dumpling.paid_quantity, 1)
        self.assertEqual(dumpling.free_quantity, 1)
        self.assertEqual(dumpling.received_quantity, 2)
        assert dumpling.spec is not None
        self.assertEqual(dumpling.spec.per_item_base_amount, 1050.0)
        self.assertEqual(dumpling.spec.total_base_amount, 2100.0)

        coke = result.items[3]
        assert coke.spec is not None
        self.assertEqual(coke.spec.per_item_base_amount, 8520.0)
        self.assertEqual(coke.spec.total_base_amount, 8520.0)

    def test_cli_json_output(self) -> None:
        sample = "[1+1] 서울우유 1L 2,980원 1개\n종량제봉투 20L 750원 1장\n"
        pkg_root = Path(__file__).resolve().parent
        proc = subprocess.run(
            [sys.executable, "-m", "receipt_parser"],
            input=sample,
            text=True,
            encoding="utf-8",
            capture_output=True,
            cwd=str(pkg_root),
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertEqual(data["summary"]["total_items"], 2)
        self.assertEqual(data["summary"]["one_plus_one_items"], 1)
        self.assertEqual(data["summary"]["non_food_items"], 1)

    def test_extra_edge_cases_bonus_packs_scale_weight_and_subline_promo(self) -> None:
        text = """
        합계금액 50,000원
        배송비:3,000원
        농심 안성탕면 125g*5봉+1봉 4,980 1 4,980
        크리넥스 순수 물티슈 80매+20매 2,900원 1팩
        롯데 빼빼로 오리지널 54g 1,700 2 3,400
            └ [1+1 할인] -1,700
        국산 돼지삼겹살 25,800 0.542 13,980
        """
        result = parse_receipt(text)
        self.assertEqual(result.summary.total_items, 4)

        ramen = result.items[0]
        assert ramen.spec is not None
        self.assertEqual(ramen.spec.per_item_base_amount, 750.0)
        self.assertEqual(ramen.spec.base_unit, "g")

        wipes = result.items[1]
        self.assertIsNone(wipes.promotion)
        self.assertTrue(wipes.is_non_food)
        assert wipes.spec is not None
        self.assertEqual(wipes.spec.per_item_base_amount, 100.0)
        self.assertEqual(wipes.spec.base_unit, "ea")

        pepero = result.items[2]
        self.assertTrue(pepero.is_one_plus_one)
        self.assertEqual(pepero.paid_quantity, 1)
        self.assertEqual(pepero.free_quantity, 1)
        self.assertEqual(pepero.received_quantity, 2)
        self.assertEqual(pepero.net_price, 1700)

        pork = result.items[3]
        self.assertEqual(pork.quantity, 0.542)
        self.assertEqual(pork.net_price, 13980)

    def test_empty_input_and_serialization(self) -> None:
        empty = parse_receipt("   \n-----\n감사합니다.\n")
        self.assertEqual(empty.items, [])
        self.assertEqual(empty.summary.total_items, 0)
        d = empty.to_dict()
        self.assertEqual(json.loads(json.dumps(d, ensure_ascii=False))["summary"]["total_net_price"], 0)


if __name__ == "__main__":
    unittest.main()
