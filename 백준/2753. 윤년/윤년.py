# 윤년이면 1, 아니면 0 출력 -> 윤년은 4의 배수이면서, 100의 배수가 아니거나 400의 배수인 것

Year = int(input())

if Year % 4 == 0:
    if Year % 100 != 0:
        print(1)
    elif Year % 400 == 0:
        print(1)
    else:
        print(0)
else:
    print(0)
