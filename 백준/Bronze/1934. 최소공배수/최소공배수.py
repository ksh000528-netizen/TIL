import math
import sys

t = int(sys.stdin.readline())  # 첫째 줄: 테스트 케이스 개수 입력

for _ in range(t):
    a, b = map(int, sys.stdin.readline().split())
    print(math.lcm(a, b))