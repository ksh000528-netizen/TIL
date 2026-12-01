############## 주의 ##############
# 입력을 받기위한 input 함수는 절대 사용하지 않습니다.
# 제한 내장 함수:  max, min
# 기본 점수 (9점): 제한 내장 함수를 사용하여 해결
# 가산점(+3점): 제한 내장 함수 없이 직접 구현 (총 12점)

def find_price_range(prices):
    pass
    # 여기에 코드를 작성하여 함수를 완성합니다.
    prices_max = -21e8
    for i in prices:
        if i >= prices_max:
            prices_max = i
    
    prices_min = 0
    for i in prices:
        if i <= prices[0]:
            prices_min = i

    Value = prices_max - prices_min

    if prices_min == prices_max:
        return Value

    Value = prices_max - prices_min

    return (f'{Value} ({prices_max} - {prices_min})')

# prices_max 는 내장함수 max를 사용하지 않고 최댓값을 if문으로 구한 것이고, prices_min은 내장함수 min을 사용하지 않고 최솟값을 구한 것입니다.
# Value 변수를 생성해 둘의 차 값을 구하여 프린트 해주었습니다! 만일 최댓값과 최솟값이 같다면 0을 리턴 할 수 있게끔 Value 값을 리턴 시켰습니다.



# 추가 테스트를 위한 코드 작성 가능
# 예) print(함수명(인자))

#####################################################
# 아래 코드를 삭제하는 경우 
# 모든 책임은 삭제한 본인에게 있습니다. 
############## 테스트 코드 삭제 금지 #################
print(find_price_range([1000, 2500, 1800, 3000, 2200]))  # 2000 (3000 - 1000)
print(find_price_range([1000, 600, 700]))                           # 0
#####################################################
