// 실무에서 '클로저'를 어떻게 사용하는가? -> 은행에서 데이터를 숨겨서 관리할 때

// 자바스크립트에서 변수를 숨기는 작업 


// private 처리 : 데이터 숨기기 (내부변수 접근할 수 없게)

// 계좌 개설 기능
function createBankAccount(initialBalance) {
    let balance = initialBalance;

    return {   // 객체 {} 리턴

        // 입금
        deposit(amount) {
            balance += amount;
            return balance
        },

        // 출금
        withdraw(amount) {
            if (amount > balance) {
                console.log('잔액 부족');
                return balance;
            }
            balance -= amount;
            return balance;
        },

        // 잔액 조회
        getBalance() {return balance;}
    };   
}
// 객체 안에 객체를 저장 (func 안에 func들을 저장)
// 외부에서는 직접 접근 불가
// 허용된 기능으로는 접근할 수 있음 - getter 함수



const account = createBankAccount(100000);
account.deposit(50000);
console.log(account.getBalance());
account.withdraw(10000);
console.log(account.getBalance());
console.log(account.balance);