"""한 줄에 한 품목이 적힌 한국어 영수증과 주문내역을 읽는다."""

from __future__ import annotations

import re


_EXCLUDE = re.compile(
    r"영수증|품명|주문번호|소계|부가세|총액|포인트|합계|결제금액|"
    r"봉투|물티슈|세제|배송[비료]|배달비|쿠폰|할인|-\s*\d[\d,]*원?$"
)
_PROMO = re.compile(r"[\[(]?\s*1\s*\+\s*1\s*(?:행사)?[\])]?")
_COUNTER = r"(?:개입|[개팩입병봉]|세트|박스)"
_COUNT = re.compile(
    rf"(?:수량\s*:?|[xX×*])\s*(\d+)(?:\s*{_COUNTER})?|(\d+)\s*{_COUNTER}"
)
_PRICE = r"(?:\d[\d,]{2,}원?|\d+원)"
_COLUMNS = re.compile(rf"\s+(?:{_PRICE}\s+)?(?:(\d{{1,2}})\s+)?{_PRICE}$")
_SIZE = re.compile(r"(\d+(?:\.\d+)?)\s*(kg|g|ml|l)", re.I)


def _quantities(line: str) -> tuple[str, int]:
    """묶음 수와 주문 수를 곱하고 뒤쪽의 영수증 가격 열을 지운다."""
    quantity = 1
    for labeled, standalone in _COUNT.findall(line):
        quantity *= int(labeled or standalone)
    line = _COUNT.sub("", line).rstrip()

    # 단가와 합계 사이 또는 합계 앞의 한두 자리 정수를 수량으로 본다.
    columns = _COLUMNS.search(line)
    if columns:
        quantity *= int(columns[1] or 1)
        line = line[:columns.start()]
    return line, quantity


def parse(text: str) -> list[dict]:
    """식품 후보를 입력 순으로 반환한다. 1+1 수량은 행사 묶음 수로 본다."""
    items = []
    for line in text.splitlines():
        if _EXCLUDE.search(line):
            continue
        line, count = _PROMO.subn(" ", line.strip())
        promo = "1+1" if count else None
        line, quantity = _quantities(line)
        if promo:
            quantity *= 2

        unit = _SIZE.search(line)
        size = None
        if unit:
            size = "".join(unit.groups())
            line = line[:unit.start()] + line[unit.end():]
        name = re.sub(r"\(\s*\)|\[\s*\]", "", line).strip()
        if re.search("[가-힣a-zA-Z]", name):
            items.append(dict(name=name, size=size, quantity=quantity, promo=promo))
    return items
