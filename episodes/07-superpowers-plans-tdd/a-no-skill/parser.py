"""한국어 영수증과 주문서의 품목 행을 해석한다. 외부 사전은 사용하지 않는다."""

import re
from math import prod

_NONFOOD = re.compile(
    r"종량제|봉투|비닐봉지|쇼핑백|장바구니|배송료|배송비|배달비|택배비|운송비|포장비|수수료|"
    r"보증금|공병|쿠폰|할인|에누리|적립금|포인트|캐시백|환불|취소|"
    r"휴지|물티슈|세제|샴푸|치약|칫솔|건전지|키친타[월올]|수세미"
)
_METADATA = re.compile(
    r"^(?:(?:전자|구매|매출|마트)?영수증|(?:온라인)?주문내역|주문번호|주문일|결제|승인|거래|사업자|가맹점|대표자|"
    r"주소|전화|연락처|TEL|카드|현금|신용|받은|거스름|거슬러|부가세|부가가치세|"
    r"과세|면세|공급가|합계|소계|총계|총액|총수량|총금액|총상품|총결제|"
    r"상품금액|상품합계|판매일|매장명|매장번호|고객명|배송지|수령인|"
    r"감사합니다|이용해주셔서|20\d\d[./-]\d|POS[:#\d]|VAT)", re.I
)
_DETAIL = re.compile(r"^(?:옵션|선택옵션|규격|수량|주문수량|구매수량)\s*(?:[:=]|\d)")
_HEADER = re.compile(r"(?:번호|NO\.?)?(?:상품명|제품명|품명|품목명?)(?:규격|단가|가격|수량|금액|합계)+", re.I)
_PROMO = re.compile(r"(?<!\d)([1-9]\d?)\s*\+\s*([1-9]\d?)(?!\d)")
_SIZE = re.compile(
    r"(?<![\d.])(\d+(?:,\d{3})*(?:\.\d+)?)\s*"
    r"(kg|mg|g|ml|cl|l|oz|㎏|㎖|ℓ|리터|밀리리터|킬로그램|그램|키로|근)"
    r"(?![a-wyz])", re.I
)
_UNIT = r"(?:개입|봉입|팩입|개|입|봉지|봉|팩|병|캔|박스|세트|묶음|상자|구|통|포|매|알|줄|망|판|모|마리|송이|단|인분|EA)"
_COUNT = re.compile(
    rf"(?:수량\s*[:=]?\s*|[*×x]\s*|(?=\d+\s*{_UNIT}))"
    rf"(\d+)\s*{_UNIT}?(?![\dA-Za-z가-힣])", re.I
)
_MONEY = r"[-+]?\d[\d,]*"
_PRICE = re.compile(
    rf"(?:판매가|주문금액|상품금액|판매금액|가격|단가|금액|합계|총액)\s*[:=]?\s*[₩￦]?\s*{_MONEY}\s*원?"
    rf"|[₩￦]\s*{_MONEY}\s*원?"
)
_COLUMNS = re.compile(rf"((?:\s+{_MONEY}(?:\s*원)?)+)$")


def _rows(text):
    """온라인 주문의 별도 옵션·수량 행은 바로 앞 상품에 붙인다."""
    pending = ""
    quantity_index = None
    for raw in text.splitlines():
        row = raw.translate(str.maketrans("＋＊：Ｘ", "+*:X"))
        row = re.sub(r"[|·•\t]+|(?<!\d),\s*|,\s+|\s*/\s*", " ", row).strip()
        if _DETAIL.match(row) and pending:
            pending += " " + row
            continue
        if pending:
            yield pending, quantity_index
            pending = ""
        compact = re.sub(r"[\s\[\]<>*#=-]", "", row)
        if _HEADER.fullmatch(compact) and "수량" in compact:
            quantity_index = int("단가" in compact.split("수량")[0])
        elif compact and not (_NONFOOD.search(compact) or _METADATA.match(compact)):
            pending = row
    if pending:
        yield pending, quantity_index


def _strip_columns(row, quantity_index):
    """끝의 숫자 열을 분리한다. 헤더가 없으면 작은 정수를 수량으로 본다."""
    columns = _COLUMNS.search(row)
    if not columns:
        return row, []
    numbers = re.findall(r"([-+]?\d[\d,]*)\s*(원?)", columns[1])
    values = [int(token.replace(",", "")) for token, _ in numbers]
    if any(value < 0 for value in values):
        return "", []
    if len(values) >= 2 and quantity_index is not None:
        counts = [values[quantity_index]]
    else:
        counts = [n for n, (_, won) in zip(values, numbers) if not won and n < 100][:1]
    return row[:columns.start()], counts


def parse(text: str) -> list[dict]:
    """한 행의 실물 수량은 묶음 배수 × 주문 수량 × 행사 한 세트 개수다."""
    items = []
    for row, index in _rows(text):
        row = re.sub(r"^(?:\d{1,3}[.)]|\d{8,14}|\d{1,3}(?=\s)(?!\s*\+))\s*", "", row)
        row = re.sub(r"(?:상품명|품명|제품명|선택옵션|옵션|규격)\s*[:=]\s*", " ", row)
        row = re.sub(r"(?:구매|주문)?수량\s*[:=]?\s*(\d+)", r" 수량\1", row)
        row = re.sub(r"([*×]|(?<![a-z])x|\d\s*(?:kg|mg|g|ml|l)x)\s+(?=\d)", r"\1", row, flags=re.I)
        row = _PRICE.sub(" ", row).strip()
        promo = None
        multiplier = 1
        if match := _PROMO.search(row):
            a, b = match.groups()
            promo = f"{a}+{b}"
            multiplier = int(a) + int(b)
            row = _PROMO.sub(" ", row)
            row = re.sub(r"행사상품|행사|프로모션|이벤트|증정", " ", row)
        row, counts = _strip_columns(row.strip(), index)
        size = None
        if match := _SIZE.search(row):
            size = match[1].replace(",", "") + match[2]
            row = _SIZE.sub(" ", row, count=1)
        counts.extend(int(m[1]) for m in _COUNT.finditer(row))
        row = _COUNT.sub(" ", row)
        row = re.sub(r"[-+]?\d[\d,]*\s*원|\(\s*\)|\[\s*\]|【\s*】", " ", row)
        name = " ".join(row.strip(" #*×:-,~_=").split())
        quantity = prod(counts) * multiplier
        if quantity > 0 and re.search(r"[가-힣A-Za-z]", name):
            items.append(dict(name=name, size=size, quantity=quantity, promo=promo))
    return items
