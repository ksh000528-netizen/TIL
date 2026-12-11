# N개의 숫자가 공백없이 주어질 때 모두 더하고 출력하기, 한 글자씩

N = int(input())
Number = input()

Sum = 0
for Num in Number:
    Sum += int(Num)

print(Sum)
