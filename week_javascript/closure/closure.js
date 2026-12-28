// 바깥 함수
function outer() { 
    const message = '안녕하세요';    // outer의 지역변수
    
    function inner () {
        console.log(message);
    }
    return inner;   // 함수를 실행하지 않고, 함수 자체를 리턴
}   


const greet = outer();
console.log(greet);
greet();  
// 클로저
// outer()는 이미 실행이 끝났음에도, 
// inner에 message가 저장되어 있어,
// message 변수를 꺼내서 쓸 수 있다


