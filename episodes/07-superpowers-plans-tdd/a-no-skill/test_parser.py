import unittest

from parser import parse


def food(name, size=None, quantity=1, promo=None):
    return {"name": name, "size": size, "quantity": quantity, "promo": promo}


class ParseTests(unittest.TestCase):
    def test_pack_and_order_multiply(self):
        self.assertEqual(parse("두부300G*2 수량 2"), [food("두부", "300G", 4)])
        self.assertEqual(parse("두부300G*2수량2"), [food("두부", "300G", 4)])

    def test_receipt_with_unit_price_first(self):
        receipt = """상품명 단가 수량 금액
        01 서울우유 1L 2,700 2 5,400
        02 종량제 봉투 20L 500 1 500
        03 풀무원 두부300g*2 2,800 2 5,600
        즉시할인 -700원
        합 계 10,800
        신용카드 10,800"""
        self.assertEqual(parse(receipt), [
            food("서울우유", "1L", 2), food("풀무원 두부", "300g", 4),
        ])

    def test_receipt_with_quantity_first(self):
        self.assertEqual(parse("품명 수량 단가 금액\n시금치 1 90 90"),
                         [food("시금치")])

    def test_multiline_order(self):
        order = """주문번호 1234
        상품명: 닭가슴살
        옵션: 100 g x 10팩
        수량: 2개
        가격: 22,000원
        배송비 3,000원"""
        self.assertEqual(parse(order), [food("닭가슴살", "100g", 20)])

    def test_compact_and_spaced_multipliers(self):
        for line in ["삼다수2Lx6입×2", "삼다수 (2L) X 6병 * 2", "삼다수 2L × 6 수량: 2", "삼다수2Lx 12"]:
            with self.subTest(line=line):
                self.assertEqual(parse(line), [food("삼다수", "2L", 12)])

    def test_promo(self):
        for line in ["[1+1] 콜라 500ml", "콜라500ml (1＋1 행사)", "1 + 1 콜라 500ml"]:
            with self.subTest(line=line):
                self.assertEqual(parse(line), [food("콜라", "500ml", 2, "1+1")])

    def test_promo_orders(self):
        self.assertEqual(parse("요거트 85g [1+1] 수량 2 4,000원"),
                         [food("요거트", "85g", 4, "1+1")])

    def test_non_food_only(self):
        self.assertEqual(parse("종량제봉투 10L\n배송비 3000원\n카드 할인 -500\n쿠폰 -200\n물티슈 50매"), [])

    def test_name_order_and_duplicates(self):
        self.assertEqual(parse("비타500 100ml 1,000원\n2% 부족할때 1.5L x 3\n비타500 100ml"),
                         [food("비타500", "100ml"), food("2% 부족할때", "1.5L", 3),
                          food("비타500", "100ml")])

    def test_order_fields(self):
        self.assertEqual(parse("상품명: 사과 | 규격: 1,000g | 수량: 2 | 금액: 8,900원"),
                         [food("사과", "1000g", 2)])

    def test_missing_fields(self):
        self.assertEqual(parse("감자\n바나나 2송이 5,980원\n팥빵(3개입) x 2"),
                         [food("감자"), food("바나나", quantity=2), food("팥빵", quantity=6)])

    def test_empty(self):
        self.assertEqual(parse("\n \t\n====\n"), [])

    def test_online_order_noise(self):
        self.assertEqual(parse("[온라인 주문내역]\n사과 수량: 3개 상품금액: 2000원\n비닐봉지 50원\n감사합니다"),
                         [food("사과", quantity=3)])

    def test_name_ending_in_x(self):
        self.assertEqual(parse("시리얼 Chex 2"), [food("시리얼 Chex", quantity=2)])


if __name__ == "__main__":
    unittest.main()
