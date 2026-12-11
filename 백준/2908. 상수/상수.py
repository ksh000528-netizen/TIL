# 상수는 숫자를 거꾸로 읽는데, 거꾸로 읽어서 두 수중 큰 수를 출력

One, Two = map(str, input().split())

One = One[::-1]
Two = Two[::-1]

if int(One) > int(Two):
    print(int(One))
else:
    print(int(Two))
