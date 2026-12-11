# 동혁이의 세탁소에 취직한 리암을 위한 거스름돈 계산 문제 0.25달러 = 쿼터, 0.1달러 = 다임, 0.05달러 = 니켈, 0.01달러 = 페니

N = int(input())

list = [25, 10, 5, 1]

for test_case in range(N):
    Change = int(input())
    result = []

    for i in range(len(list)):
        result.append(Change//list[i])
        Change -= list[i] * result[i]

    print(*result)
