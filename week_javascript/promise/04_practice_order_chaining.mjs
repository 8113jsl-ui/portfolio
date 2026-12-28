/*
 =====================================================================
  [비동기 04 · 실무 연습] then 체이닝 — 쇼핑몰 주문 처리                      ★★★☆☆
 =====================================================================
  📗 학생용 : TODO 1 ~ 6 을 완성하세요
  🏢 상황
    쇼핑몰 백엔드 팀에 합류했다. 주문 1건은 "재고 확인 → 결제 → 배송 요청" 순서로 처리되고,
    각 단계는 다른 서버에 요청하므로 시간이 걸린다. 앞 단계가 끝나야 다음 단계를 시작할 수 있다.
  🎯 학습 목표
    · Promise 를 return 하는 함수를 만들어 then 으로 평평하게 연결한다
    · 앞 단계의 결과(가격, 결제번호)를 다음 단계로 전달한다
    · 실무에서 흔한 "return 누락" 버그를 찾아 고친다
  📌 요구사항
    ① checkStock · pay · requestDelivery 를 "Promise 를 return 하는 함수"로 작성 (delay 사용)
    ② processOrder(order) : 세 함수를 체이닝해서 return
    ③ calcPrice() : 40000 → 10% 할인 → (100ms 뒤) 배송비 3000 더하기 → 출력, return 이 없는 then 다음 값 출력
    ④ showCoupons(name) : getUser → getCoupons → console.log 를 중첩 없이 연결
    ⑤ sendReceipt(order) : 영수증 대신 undefined 가 출력되는 버그를 찾아 고치기
    ⑥ ②→③→④→⑤ 를 하나의 체인으로 이어 순서대로 실행. processOrder 호출 직후 상태도 inspect 로 출력
  ▶ 실행 : node 04_practice_order_chaining_student.mjs
  ✅ 완성 기준 (터미널 출력)
     호출 직후 : Promise { <pending> }
     [재고] 확인 : 무선 키보드 2개
     [결제] 승인 : 80000원 (P-5001)
     결과 : andy님 주문 완료 (배송번호: D-9001)
     금액 계산 : 40000 → 36000 → 39000
     return 이 없으면 : undefined
     andy님(VIP) → 쿠폰 3장
     영수증 발송 : O-1001
     체인 끝
 =====================================================================
*/
import { inspect } from 'node:util';

// ── 제공 코드 (수정하지 않습니다) ─────────────────────────────────────
let nextPayId = 5001;
let nextDeliveryId = 9001;
const delay = (ms, value) => new Promise(resolve => setTimeout(() => resolve(value), ms));
const priceTable = { '무선 키보드': 40000, '마우스': 25000 };
const myOrder = { id: 'O-1001', user: 'andy', item: '무선 키보드', count: 2 };
const getUser = name => delay(100, { name, grade: 'VIP', coupons: 3 });
const getCoupons = user => delay(100, user.name + '님(' + user.grade + ') → 쿠폰 ' + user.coupons + '장');
// ─────────────────────────────────────────────────────────────────────

// TODO 1 : Promise 를 return 하는 세 함수
//   checkStock(order)      : 100ms 뒤 '[재고] 확인 : 상품명 수량개' 출력
//                            → order 에 total(가격 × 수량)을 추가한 새 객체 전달. 가격은 priceTable 에서 찾는다
//   pay(order)             : 100ms 뒤 '[결제] 승인 : 금액원 (P-번호)' 출력
//                            → order 에 payId 를 추가한 새 객체 전달. 번호는 nextPayId++ 사용
//   requestDelivery(order) : 50ms 뒤 '이름님 주문 완료 (배송번호: D-번호)' 문자열 전달. 번호는 nextDeliveryId++ 사용
//   힌트 : delay(100).then(() => { …; return { ...order, 새속성: 값 }; })
const checkStock = order => {
    // 여기에 작성
    const total = priceTable[order.item] * order.count;
    return delay(2000).then(() => {console.log('[재고] 확인 : ' + order.item + ' ' + order.count + '개'); return { ...order, total: total }; });
};
const pay = order => {
    // 여기에 작성
    return delay(2000).then(() => {console.log('[결제] 승인 : ' + order.total + '원 (P-' + nextPayId + ')'); return { ...order, payId: nextPayId++ }; });
};
const requestDelivery = order => {
    // 여기에 작성
    return delay(1000).then(() => order.user + '님 주문 완료 (배송번호: D-' + nextDeliveryId++ + ')');
};

// TODO 2 : 재고 확인 → 결제 → 배송 요청을 체이닝해서 return
function processOrder(order) {
    // 여기에 작성
    return checkStock(order).then(pay).then(requestDelivery);
}

// TODO 3 : 40000 으로 이행된 Promise 에서 시작
//   → 10% 할인 (일반 값 return)
//   → 100ms 뒤 배송비 3000 을 더한 값 (Promise return)
//   → '금액 계산 : 40000 → 36000 → 결과' 출력
//   → 아무것도 return 하지 않는 then
//   → 'return 이 없으면 : 받은 값' 출력
function calcPrice() {
    // 여기에 작성
    return Promise.resolve(40000)
    .then(v => v * 0.9)
    .then(v => delay(2000, v + 3000))
    .then(v => console.log('금액 계산 : 40000 → 36000 → ' + v))
    .then(() => {})
    .then(v => console.log('return 이 없으면 : ' + v))
}

// TODO 4 : 아래 중첩 코드를 평평한 체인으로 바꾸고, Promise 를 return 하기
// function showCoupons(name) {
//     getUser(name).then(user => {
//         getCoupons(user).then(text => {
//             console.log(text);
//         });
//     });
// }

const showCoupons = name => {
    return getUser(name)
    .then(getCoupons)
    .then(text => console.log(text)); 
}



// TODO 5 : '영수증 발송 : O-1001' 이 나와야 하는데 undefined 가 출력된다. 원인을 찾아 고치기
function sendReceipt(order) {
    return delay(1000, order)
        .then(o => delay(2000, '영수증 발송 : ' + o.id))
        .then(message => console.log(message));
}


// TODO 6 : [실행] 하나의 체인으로 연결
//   1. processOrder(myOrder) 의 반환값을 변수 pending 에 담고 '호출 직후 : 상태' 를 inspect 로 출력
//   2. pending 에 이어서 : '결과 : …' 출력 → calcPrice → showCoupons → sendReceipt → '체인 끝' 출력
//   힌트 : 매개변수가 필요한 함수는 then 에 어떻게 넘겨야 할까?
const pending = processOrder(myOrder);
console.log('호출 직후 : ' + inspect(pending));
pending.then(result => console.log('결과 : ' + result))
    .then(calcPrice)
    .then(() => showCoupons(myOrder.user))
    .then(() => sendReceipt(myOrder))
    .then(() => console.log('체인 끝'));


// 🤔 생각해 보기
//   1) checkStock 에서 return { ...order, total } 을 빼먹으면 pay 에서 무슨 일이 생길까?
//   2) TODO 6 에서 .then(sendReceipt(myOrder)) 로 쓰면 영수증은 언제 발송될까? 실무에서는 왜 위험할까?
