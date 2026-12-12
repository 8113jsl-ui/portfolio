# [위반]: 정사각형은 직사각형이다(수학적으로)? -> 코드에서는 치환 불가
class Rectangle:
    def __init__(self, w, h):
        self._w, self._h = w, h
    def set_width(self, w):
        self._w = w
    def set_height(self, h):
        self._h = h
    def area(self):
        return self._w * self._h

class Square(Rectangle):
    def __init__(self, size):
        super().__init__(size, size)
    def set_width(self, w):            # 정사각형 유지를 위해 동작을 바꿈
        self._w = self._h = w
    def set_height(self, h):
        self._w = self._h = h

def resize_and_check(rect: Rectangle):
    rect.set_width(5)
    rect.set_height(4)
    return rect.area()                 # 사용하는 쪽은 20을 기대

print("Rectangle:", resize_and_check(Rectangle(1, 1)))
print("Square   :", resize_and_check(Square(1)))   # 16 -> 기대 깨짐


# [개선]: 공통 상위 타입은 '넓이를 가진다'까지만 약속
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self): ...

class Rect(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h
    def area(self):
        return self.w * self.h

class Sq(Shape):
    def __init__(self, size):
        self.size = size
    def area(self):
        return self.size ** 2

# 원문 예제: 반환 타입이 같아야 치환 가능
class AreaCalculator:
    def __init__(self, shapes):
        self.shapes = shapes
    def sum(self):
        return sum(s.area() for s in self.shapes)        # 항상 숫자 반환

class VolumeCalculator(AreaCalculator):
    def sum(self):
        return super().sum() * 2                        # [O] 숫자 반환 유지
        # return [super().sum()]                        # [X] 리스트 반환 -> 부모 대체 불가

shapes = [Rect(5, 4), Sq(4)]
for calc in (AreaCalculator(shapes), VolumeCalculator(shapes)):
    print(type(calc).__name__, "->", f"{calc.sum():,}")  # 둘 다 숫자로 다룸