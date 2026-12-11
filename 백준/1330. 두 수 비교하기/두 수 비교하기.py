# 두 정수 A랑 B 비교하는 프로그램 작성

A, B = map(int, input().split())

if A > B:
    print('>')
elif A < B:
    print('<')
elif A == B:
    print('==')
