import http from 'k6/http';
import { check } from 'k6';

const BASE = __ENV.BASE_URL || 'http://localhost:3000';

export const options = {
    scenarios: {
        // 0~10초: 가상 사용자 20명이 /wait 를 반복 요청
        wait: { executor: 'constant-vus', vus: 20, duration: '10s', exec: 'waitTest' },
        // 12초부터: 20명이 /block 을 반복 요청
        block: { executor: 'constant-vus', vus: 20, duration: '10s', startTime: '12s', exec: 'blockTest' },
    },
    thresholds: {
        'http_req_duration{scenario:wait}': ['p(95)<200'],
        'http_req_duration{scenario:block}': ['p(95)>1500'], // 느린 것을 확인하려는 실험용 기준
        'http_reqs{scenario:wait}': ['count>0'],   // 경로별 처리 건수 출력용
        'http_reqs{scenario:block}': ['count>0'],
    },
};

export function waitTest() {
    const res = http.get(BASE + '/wait');
    check(res, { '/wait 200': (r) => r.status === 200 });
}

export function blockTest() {
    const res = http.get(BASE + '/block');
    check(res, { '/block 200': (r) => r.status === 200 });
}