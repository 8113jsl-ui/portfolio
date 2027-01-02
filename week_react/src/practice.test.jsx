import { fireEvent, render, screen } from '@testing-library/react';
import Jsx from './practice/P1_Jsx';
import Component from './practice/P2_Component';
import Props from './practice/P3_Props';
import Event from './practice/P4_Event';
import State from './practice/P5_State';
import Conditional from './practice/P6_Conditional';
import Form from './practice/P7_Form';
import Immutable from './practice/P8_Immutable';

const click = (name) => fireEvent.click(screen.getByRole('button', { name }));
const items = () => screen.getAllByRole('listitem').map((li) => li.textContent);

test('JSX: 변수와 계산 결과를 출력한다', () => {
  render(<Jsx />);
  expect(screen.getByRole('heading').textContent).toBe('홍길동');
  expect(screen.getByText('다음 달 목표 기술 수: 4')).toBeTruthy();
});

test('컴포넌트: MenuItem을 세 번 재사용한다', () => {
  render(<Component />);
  expect(items()).toEqual(['아메리카노', '아메리카노', '아메리카노']);
});

test('props: 상품마다 이름과 가격을 출력한다', () => {
  render(<Props />);
  expect(items()).toEqual(['키보드: 30000원', '마우스: 15000원', '모니터: 200000원']);
});

test('이벤트: 누른 버튼의 이름을 부모가 받는다', () => {
  const alert = vi.spyOn(window, 'alert').mockImplementation(() => {});
  render(<Event />);
  click('바나나 좋아요');
  expect(alert).toHaveBeenCalledWith('바나나를 좋아합니다');
  alert.mockRestore();
});

test('이벤트: 링크의 기본 이동을 막는다', () => {
  render(<Event />);
  // fireEvent는 preventDefault가 호출되면 false를 돌려준다
  expect(fireEvent.click(screen.getByRole('link'))).toBe(false);
});

test('state: 0보다 작아지지 않고 초기화된다', () => {
  const { container } = render(<State />);
  const count = () => container.querySelector('#count').textContent;
  click('감소');
  expect(count()).toBe('0');
  click('증가');
  click('증가');
  expect(count()).toBe('2');
  click('초기화');
  expect(count()).toBe('0');
});

test('조건부 화면: 선택한 목록만 보인다', () => {
  render(<Conditional />);
  expect(items()).toHaveLength(6);
  click('프론트엔드');
  expect(items()).toEqual(['HTML5', 'CSS3', 'React']);
  click('백엔드');
  expect(items()).toEqual(['Java', 'Spring Boot', 'MySQL']);
});

test('폼: 공백은 거부하고 입력값은 등록한 뒤 비운다', () => {
  render(<Form />);
  const input = screen.getByRole('textbox');
  input.value = '   ';
  click('등록');
  expect(screen.getByText('빈값입니다')).toBeTruthy();
  input.value = 'React';
  click('등록');
  expect(screen.getByText('등록: React')).toBeTruthy();
  expect(input.value).toBe('');
});

test('불변성: 할 일을 추가하고 삭제한다', () => {
  render(<Immutable />);
  click('추가');
  expect(items()).toHaveLength(3);
  fireEvent.click(screen.getAllByRole('button', { name: '삭제' })[0]);
  expect(screen.queryByText('JSX 복습')).toBeNull();
});

test('불변성: 누른 할 일만 완료 표시가 바뀐다', () => {
  render(<Immutable />);
  const first = screen.getByText('JSX 복습');
  fireEvent.click(first);
  expect(first.style.textDecoration).toBe('line-through');
  expect(screen.getByText('props 복습').style.textDecoration).toBe('none');
  fireEvent.click(first);
  expect(first.style.textDecoration).toBe('none');
});
