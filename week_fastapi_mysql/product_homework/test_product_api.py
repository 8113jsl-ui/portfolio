import os

import pytest
from fastapi.testclient import TestClient

import main

# 실제 데이터와 섞이지 않게 테스트 전용 DB를 만들고 끝나면 지운다
TEST_DB = "fastapi_product_test"


@pytest.fixture(scope="module")
def client():
    main.DB_CONFIG.update(database=TEST_DB, port=int(os.getenv("DB_PORT", "3306")))
    with TestClient(main.app) as c:
        yield c
    with main.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"DROP DATABASE {TEST_DB}")


@pytest.fixture(autouse=True)
def empty_table(client):
    with main.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE product")


def add(client, code="KB-0001", name="무선 키보드", price=45000, stock=0):
    res = client.post("/api/products", json={"code": code, "name": name, "price": price, "stock": stock})
    assert res.status_code == 201
    return res.json()["id"]


def search(client, q):
    return [p["name"] for p in client.get("/api/products", params={"q": q}).json()]


def test_create_and_get(client):
    pid = add(client, stock=3)
    body = client.get(f"/api/products/{pid}").json()
    assert (body["code"], body["price"], body["stock"]) == ("KB-0001", 45000, 3)


def test_duplicate_code(client):
    add(client)
    res = client.post("/api/products", json={"code": "KB-0001", "name": "다른 상품", "price": 1})
    assert res.status_code == 409


@pytest.mark.parametrize("field, value", [("code", "kb-0001"), ("name", ""), ("price", -1), ("stock", 100_001)])
def test_invalid_input(client, field, value):
    data = {"code": "KB-0001", "name": "무선 키보드", "price": 45000, "stock": 0, field: value}
    assert client.post("/api/products", json=data).status_code == 422


def test_unknown_product(client):
    assert client.get("/api/products/999").status_code == 404
    assert client.delete("/api/products/999").status_code == 404


def test_same_price(client):
    pid = add(client)
    assert client.put(f"/api/products/{pid}/price", json={"price": 45000}).status_code == 400
    assert client.put(f"/api/products/{pid}/price", json={"price": 39000}).json()["price"] == 39000


def test_stock_in_out(client):
    pid = add(client, stock=5)
    assert client.post(f"/api/products/{pid}/stock-in", json={"quantity": 3}).json()["stock"] == 8
    assert client.post(f"/api/products/{pid}/stock-out", json={"quantity": 9}).status_code == 400
    assert client.post(f"/api/products/{pid}/stock-out", json={"quantity": 8}).json()["stock"] == 0


def test_search_name_and_code(client):
    add(client, code="KB-0001", name="무선 키보드")
    add(client, code="MS-0001", name="게이밍 마우스")
    assert search(client, "키보드") == ["무선 키보드"]
    assert search(client, "MS-") == ["게이밍 마우스"]


@pytest.mark.parametrize("q, expected", [("%", ["100% 면 티셔츠"]), ("_", ["USB_C 케이블"]), ("\\", ["역슬래시\\상품"])])
def test_search_special_characters(client, q, expected):
    add(client, code="AA-0001", name="100% 면 티셔츠")
    add(client, code="AA-0002", name="USB_C 케이블")
    add(client, code="AA-0003", name="역슬래시\\상품")
    assert search(client, q) == expected


def test_delete(client):
    pid = add(client, stock=1)
    assert client.delete(f"/api/products/{pid}").status_code == 400
    client.post(f"/api/products/{pid}/stock-out", json={"quantity": 1})
    assert client.delete(f"/api/products/{pid}").status_code == 200
    assert client.get(f"/api/products/{pid}").status_code == 404


def test_delete_when_stock_arrives_after_check(client, monkeypatch):
    pid = add(client)
    find = main.get_product_or_404

    # 재고 0을 확인한 직후 다른 직원이 5개를 입고한 상황
    def find_then_stock_in(product_id):
        product = find(product_id)
        main.db_increase_stock(product_id, 5)
        return product

    monkeypatch.setattr(main, "get_product_or_404", find_then_stock_in)
    assert client.delete(f"/api/products/{pid}").status_code == 400
    assert main.db_get_product(pid)["stock"] == 5
