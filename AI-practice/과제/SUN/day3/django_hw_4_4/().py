# coding: utf-8
Garage.objects.filter(location = '독도')
Garage.objects.filter(capacity__lte = 30)
for garage in Garage.objects.filter(is_parking_avaliable = True):
    print(garage.location)
