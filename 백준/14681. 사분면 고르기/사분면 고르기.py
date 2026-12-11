# 4분위 중 어디에 해당하는지 알려주는 프로그램 작성

X = int(input())
Y = int(input())

if X >= 0:
    if Y >= 0:
        print(1)
    elif Y < 0:
        print(4)
elif X < 0:
    if Y >= 0:
        print(2)
    elif Y < 0:
        print(3)
