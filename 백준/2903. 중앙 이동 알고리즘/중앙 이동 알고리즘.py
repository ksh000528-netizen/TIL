# 정사각형을 계속 최소한의 점으로 나누는 알고리즘 (초기 - 점 4개, 1번 - 점 9개, 2번 - 점 25개, 5번 - 점 1089개)

Num = int(input())
Count = (2+(2-1))

if Num == 1:
    print(Count*Count)
else:
    for i in range(1, Num):
        Count = (Count+(Count-1))
        result = Count * Count
    print(result)
