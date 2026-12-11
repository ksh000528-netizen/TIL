# 10진법 수 N이 주어진다. 이 수를 B진법으로 바꿔 출력하는 프로그램을 작성하시오.

N, B = map(int, input().split())
symbols = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
lst = ""

while N > 0:
    result = N%B
    N = N//B
    lst += symbols[result]

print(lst[::-1])
