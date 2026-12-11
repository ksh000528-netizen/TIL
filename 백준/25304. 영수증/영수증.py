# 영수증에 적힌, 구매한 각 물건의 가격과 개수
# 구매한 물건들의 총 금액을 보고, 구매한 물건의 가격과 개수로 계산한 총 금액이 영수증과 일치하는지

Receipt = int(input())
N = int(input())
Number_of_items = [list(map(int, input().split())) for _ in range(N)]

Sum = 0

for i in range(len(Number_of_items)):
    Sum += (Number_of_items[i][0] * Number_of_items[i][1])

if Sum == Receipt:
    print('Yes')
else:
    print('No')
