# A와 B를 입력 받은 다음, A + B를 출력하는 프로그램 작성
flag = 1
while flag > 0:
    A, B = map(int, input().split())
    if A == 0 and B == 0:
        flag = 0
    else:
        print(A+B)
