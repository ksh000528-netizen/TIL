# 처음 1초는 기본 설정, 다음 숫자 넘어 갈 때 1초 그리고 숫자를 더하면 됩니다.

Dial = [[""], [""], ["A", "B", "C"], ["D", "E", "F"], ["G", "H", "I"], ["J", "K", "L"], ["M", "N", "O"], ["P", "Q", "R", "S"], ["T", "U", "V"], ["W", "X", "Y", "Z"], [""]]
Number = list(map(str, input()))
Count = 0

for i in range(len(Number)):
    for j in range(len(Dial)):
        for k in range(len(Dial[j])):
            if Number[i] == Dial[j][k]:
                Count += j
                Count += 1

print(Count)
