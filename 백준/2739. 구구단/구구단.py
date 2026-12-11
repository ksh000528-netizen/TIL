# N을 입력 받은 뒤, 구구단 N단을 출력하는 프로그램을 작성하시오.

N = int(input())

for Multiply in range(1, 10):
    print(f'{N} * {Multiply} = {N*Multiply}')
