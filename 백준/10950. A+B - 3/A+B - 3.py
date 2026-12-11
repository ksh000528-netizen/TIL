# 두 정수 A와 B를 입력 받은 다음, A+B를 출력하는 프로그램 작성하기

T = int(input())

for test_case in range(1, T+1):
    A, B = map(int, input().split())
    print(A+B)
