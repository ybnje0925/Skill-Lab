import unittest

from parser import parse


def item(name, size=None, quantity=1, promo=None):
    return dict(name=name, size=size, quantity=quantity, promo=promo)


class ReceiptTests(unittest.TestCase):
    def test_ordered_food(self):
        self.assertEqual(parse("배 1,200원\n\n밤 990원"), [item("배"), item("밤")])

    def test_exclusions(self):
        receipt = ("상품명 수량 금액\n종량제봉투 20L 600원\n배송비 3,000원\n"
                   "쿠폰할인 -500원\n합계 3,100원")
        self.assertEqual(parse(receipt), [])

    def test_unit(self):
        self.assertEqual(parse("우유 1.5 L 3,000원"), [item("우유", "1.5L")])

    def test_bundles(self):
        self.assertEqual(
            parse("두부300G*2 수량 2\n생수 500ml × 6개 수량: 3"),
            [item("두부", "300G", 4), item("생수", "500ml", 18)],
        )

    def test_promotion(self):
        self.assertEqual(
            parse("[1+1] 요구르트 80mL\n커피 250ml (1 + 1) 수량 2"),
            [item("요구르트", "80mL", 2, "1+1"), item("커피", "250ml", 4, "1+1")],
        )

    def test_paper(self):
        self.assertEqual(
            parse("당근 1kg 2,000 2 4,000\n밤 3 1500"),
            [item("당근", "1kg", 2), item("밤", None, 3)],
        )

    def test_product_name(self):
        self.assertEqual(
            parse("(국산) 100% 사과즙 120ml x 10팩 12,000원\n비타500 2개"),
            [item("(국산) 100% 사과즙", "120ml", 10), item("비타500", None, 2)],
        )

    def test_online(self):
        self.assertEqual(
            parse("우유 (900ml×2팩) 6,000원 수량 3개"), [item("우유", "900ml", 6)]
        )

    def test_nonfood(self):
        receipt = ("주문번호 12345\n비닐봉투 100\n물티슈 80매\n주방세제 1L\n"
                   "배달비 1000원\n쿠폰 -200\n총 결제금액 9300\n--------")
        self.assertEqual(parse(receipt), [])

    def test_label(self):
        self.assertEqual(
            parse("바나나우유 240mL 1+1 행사 1,800원\n참치 100gX3입 2세트"),
            [item("바나나우유", "240mL", 2, "1+1"), item("참치", "100g", 6)],
        )

    def test_totals(self):
        receipt = ("영수증\n품명 단가 수량 금액\n소계 4,000\n부가세 340\n"
                   "총액 4340\n배송료 0원\n포인트 적립 4")
        self.assertEqual(parse(receipt), [])

    def test_counter(self):
        self.assertEqual(
            parse("우유 900ml 2병\n간식 40g x 3개입 2봉\n사과 2kg 1박스"),
            [item("우유", "900ml", 2), item("간식", "40g", 6), item("사과", "2kg")],
        )
